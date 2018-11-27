from sqlalchemy import event, exc
import logging
from sqlalchemy.sql import util as sql_util
from sqlalchemy.engine import base

log = logging.getLogger(__name__)

def default_intercept_statement(stmt, parameters, context):
    """function which intercepts INSERT/UPDATE/DELETE statements."""

    return context is not None and context.is_crud

def listen(
            engine,
            intercept_exception,
            intercept_statement=default_intercept_statement,
            retries=3,
            reconnect=True):
    """establish transaction replay for the given :class:`.Engine`.

    :param engine: an :class:`.Engine` instance.

    :param intercept_exception: callable which will return True or
     False given a DBAPI exception object.  if True, it means that
     this operation is subject to "transaction replay".

    :param intercept_statement: callable which will return True or
     False given the statement being executed; if True, it means the
     statement should be logged for an potential "transaction replay"
     operation.   The default is to intercept INSERT, UPDATE and
     DELETE statements only.

    :param retries: number of times to retry.

    :param reconnect: if True, the database connection should be re-established
     when the exception occurs; this will also invalidate all connections
     in the connection pool for reconnect.

    """

    @event.listens_for(engine, "begin")
    def start_replay(conn):
        assert 'replay_statements' not in conn.info
        conn.info['replay_statements'] = []

    @event.listens_for(engine, "commit")
    @event.listens_for(engine, "rollback")
    def end_replay(conn):
        conn.info.pop('replay_statements', None)

    @event.listens_for(engine, "checkin")
    def end_replay_pool(dbapi_connection, connection_record):
        connection_record.info.pop('replay_statements', None)

    @event.listens_for(engine, "do_execute", retval=True)
    def replay_do_execute(cursor, statement, parameters, context):
        return _exec_w_replay(
                    context,
                    cursor,
                    context.dialect.do_execute,
                    statement, parameters
                )

    @event.listens_for(engine, "do_executemany", retval=True)
    def replay_do_executemany(cursor, statement, parameters, context):
        return _exec_w_replay(
                    context,
                    cursor,
                    context.dialect.do_executemany,
                    statement, parameters
                )

    @event.listens_for(engine, "do_execute_no_params", retval=True)
    def replay_do_execute_no_params(cursor, statement, parameters, context):
        return _exec_w_replay(
                    context,
                    cursor,
                    context.dialect.do_execute_no_params,
                    statement, parameters
                )

    def _exec_w_replay(context, cursor, meth, statement, parameters):
        if intercept_statement(statement, parameters, context):
            ReplayContext.from_execution_context(context, statement, parameters)

        replay = False
        for retry in range(retries):
            try:
                if replay:
                    if reconnect:
                        cursor = _reconnect(context)
                    _replay(context, cursor, retry, retries)
                if context.no_parameters:
                    meth(cursor, statement, context)
                else:
                    meth(cursor, statement, parameters, context)
                return True
            except context.dialect.dbapi.Error as e:
                if not intercept_exception(e):
                    raise
                elif isinstance(
                            context.root_connection._Connection__transaction,
                            (base.TwoPhaseTransaction, base.NestedTransaction)):
                        log.error("Cannot replay when two-phase or nested "
                                        "transaction is in progress; DBAPI "
                                        "exception will be raised")
                        raise
                else:
                    log.info("(attempt: %d of %d) Intercepted replay "
                        "exception %s; %s" % (retry + 1, retries, e,
                                    "giving up" if retry + 1 == retries
                                                else "trying again"))
                    replay = True
        else:
            if reconnect:
                cursor = _reconnect(context)
            raise


class ReplayContext(object):
    def __init__(self, ctx, statement, parameters):
        self.execution_options = ctx.execution_options
        self.executemany = ctx.executemany
        self.statement = statement

        if not self.executemany:
            parameters = [parameters]

        self.parameters = parameters

        # TODO: other things

    @classmethod
    def from_execution_context(self, ctx, statement, parameters):
        if 'replay_statements' in ctx.root_connection.info:
            rep = ReplayContext(ctx, statement, parameters)
            ctx.root_connection.info['replay_statements'].append(rep)
            return rep
        else:
            return None

    def as_context(self, context):
        cls = context.dialect.execution_ctx_cls
        rep = cls.__new__(cls)
        rep.execution_options = self.execution_options
        rep.statement = self.statement
        rep.parameters = self.parameters
        rep.executemany = self.executemany
        rep.root_connection = context.root_connection
        rep.dialect = context.dialect
        rep.cursor = context.cursor

        # TODO: other things

        return rep

def _reconnect(context):
    sqla_conn = context.root_connection
    info = dict(sqla_conn.info)
    pool = sqla_conn.engine.pool

    pool._invalidate(sqla_conn.connection)

    # this is a re-connection of the DBAPI
    # conn in place, without even doing a pool checkin.
    # we can also use the traditional connection.invalidate()
    # system here but we then have more bookkeeping to worry about
    # (tlocal or not, connection branches, etc.)

    log.info("Reconnecting...")

    sqla_conn.connection.invalidate(_reconnect=True)
    sqla_conn.info.update(info)

    context.cursor = context.create_cursor()
    return context.cursor

def _replay(context, cursor, retry, retries):
    for replay in context.root_connection.info.get('replay_statements', ()):
        rep_ctx = replay.as_context(context)

        statement, parameters = rep_ctx.statement, rep_ctx.parameters

        if not rep_ctx.executemany:
            parameters = parameters[0]

        if context.root_connection._echo:
            context.engine.logger.info("REPLAYING (%d of %d): %s" %
                                (retry, retries, statement))
            context.engine.logger.info("%r",
                    sql_util._repr_params(parameters, batches=10))

        if context.root_connection._has_events:
            for fn in context.root_connection.dispatch.before_cursor_execute:
                statement, parameters = \
                            fn(context.root_connection, cursor,
                                        statement, parameters,
                                        rep_ctx, rep_ctx.executemany)

        if rep_ctx.executemany:
            rep_ctx.dialect.do_executemany(cursor,
                                    statement, parameters, rep_ctx)
        elif rep_ctx.no_parameters:
            rep_ctx.dialect.do_execute_no_params(cursor,
                                    statement, rep_ctx)
        else:
            rep_ctx.dialect.do_execute(cursor,
                                    statement,
                                    parameters, rep_ctx)

        if context.root_connection._has_events:
            context.root_connection.dispatch.after_cursor_execute(
                                                context.root_connection,
                                                cursor,
                                                statement,
                                                parameters,
                                                rep_ctx,
                                                rep_ctx.executemany)
