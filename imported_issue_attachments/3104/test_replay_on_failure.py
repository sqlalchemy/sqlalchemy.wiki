from sqlalchemy.testing import fixtures, engines, config, assert_raises, eq_
from sqlalchemy.testing.schema import Table, Column
from sqlalchemy.testing import mock
from sqlalchemy import exc, util, Integer, String, event, select, literal_column, text
import itertools

from sqlalchemy.ext import replay_on_failure


class RealReplayTest(fixtures.TablesTest):
    run_define_tables = 'once'
    run_create_tables = 'once'
    run_inserts = None
    run_deletes = 'each'

    @classmethod
    def define_tables(cls, metadata):
        Table('data_one', metadata,
                Column('id', Integer, primary_key=True,
                         test_needs_autoincrement=True),
                Column('data', String(50)),
            )

    @classmethod
    def setup_class(cls):
        super(RealReplayTest, cls).setup_class()
        cls._setup_replay_comparisons()

    @classmethod
    def _setup_replay_comparisons(cls):
        """run a regular set of statements and gather what the cursor.execute()
        calls look like.

        this brings us past dialect-specific compilation and parameter
        formatting to gather what the backend being tested will be
        receiving at the DBAPI cursor level.

        the statements are then stored in a collection where they are
        used by individual tests.

        """

        class ProxyCursor(engines.DBAPIProxyCursor):
            def execute(self, stmt, parameters=None):
                assert_sql.execute(stmt, parameters)
                return super(ProxyCursor, self).execute(stmt, parameters)

            def executemany(self, stmt, parameters=None):
                assert_sql.executemany(stmt, parameters)
                return super(ProxyCursor, self).executemany(stmt, parameters)
        assert_sql = mock.Mock()
        e = engines.proxying_engine(cursor_cls=ProxyCursor)
        conn = e.connect()
        trans = conn.begin()
        data_one = cls.tables.data_one

        cls.statements = statements = util.OrderedDict()
        for name, stmt, params in [
                ("crud_1", data_one.insert(), dict(data='d1')),
                ("crud_2", data_one.insert(), dict(data='d2')),
                ("sel_1", select([data_one.c.id]).where(data_one.c.data == 'd2'), {}),
                ("crud_3", data_one.insert(),
                        [dict(data='d4'), dict(data='d5'), dict(data='d6')]),
                ("crud_4", data_one.update().where(data_one.c.data == 'd1').values(data='d3'), {}),
                ("boom_1", select([literal_column("'BOOM'")]), {})
            ]:
            assert_sql.mock_calls[:] = []
            conn.execute(stmt, params)
            statements[name] = (stmt, params, list(assert_sql.mock_calls))
        trans.rollback()

    def _play_transaction(self, engine, use_transaction,
                    expect_failure, include_crud, expect_close):
        conn = engine.connect()
        fairy_conn = conn.connection
        dbapi_conn = fairy_conn.connection
        rec = fairy_conn._connection_record
        if use_transaction:
            conn.begin()

        self.assert_sql.mock_calls[:] = []
        if include_crud:
            self.expected_replay = expected_replay = []
            self.expected_initial = expected_initial = []
            for name, (stmt, params, calls) in self.statements.items():
                if name.startswith("boom"):
                    continue
                conn.execute(stmt, params)
                expected_initial.extend(calls)
                if name.startswith("crud"):
                    expected_replay.extend(calls)

        boom, boom_params, self.boom_expected = self.statements["boom_1"]

        if expect_failure:
            assert_raises(
                exc.InterfaceError,
                conn.execute, boom, boom_params
            )
        else:
            result = conn.execute(boom, boom_params)
            eq_(result.scalar(), "BOOM")

        assert conn.connection._connection_record.starttime >= \
                                conn.engine.pool._invalidate_time
        if expect_close:
            assert conn.connection is fairy_conn
            assert conn.connection.connection is not dbapi_conn
            #assert rec.starttime < \
            #                    conn.engine.pool._invalidate_time
        else:
            assert conn.connection is fairy_conn
            assert conn.connection.connection is dbapi_conn
            assert fairy_conn._connection_record.starttime >= \
                                conn.engine.pool._invalidate_time


    def _fixture(self, total_failures=2, close=True, oneconn=False,
                    total_reconnect_failures=0):
        InterfaceError = config.db.dialect.dbapi.InterfaceError
        raise_on_reconnect = [0]

        class ProxyCursor(engines.DBAPIProxyCursor):

            def execute(self, stmt, parameters=None):
                assert_sql.execute(stmt, parameters)
                if "BOOM" in stmt and next(e.failures) < total_failures:
                    if close:
                        raise_on_reconnect[0] = total_reconnect_failures
                        self.close()
                        self.connection.close()
                    raise InterfaceError("Error! %s" % stmt)
                else:
                    return super(ProxyCursor, self).execute(stmt, parameters)

            def executemany(self, stmt, parameters=None):
                assert_sql.executemany(stmt, parameters)
                if "BOOM" in stmt and next(e.failures) < total_failures:
                    if close:
                        raise_on_reconnect[0] = total_reconnect_failures
                        self.close()
                        self.connection.close()
                    raise InterfaceError("Error! %s" % stmt)
                else:
                    return super(ProxyCursor, self).executemany(stmt, parameters)

        class ProxyConnection(engines.DBAPIProxyConnection):
            def __init__(self, engine, cursor_cls):
                if raise_on_reconnect[0]:
                    raise_on_reconnect[0] -= 1
                    next(e.failures)
                    raise InterfaceError("Error! BOOM")
                super(ProxyConnection, self).__init__(engine, cursor_cls)

        def intercept_exception(exception):
            return isinstance(exception, InterfaceError) and \
                "BOOM" in str(exception)

        options = {}
        if oneconn:
            options["pool_size"] = 1
            options["max_overflow"] = 0
        e = engines.proxying_engine(conn_cls=ProxyConnection,
                        cursor_cls=ProxyCursor, options=options)

        e.failures = itertools.count(0)

        self.assert_sql = assert_sql = mock.Mock()

        replay_on_failure.listen(
            e,
            intercept_exception,
            reconnect=close,
        )

        return e

    def test_success(self):
        e = self._fixture()
        r = e.execute(select([1]))
        eq_(r.first(), (1, ))

    def test_regular_exception(self):
        e = self._fixture(total_failures=1, close=True)
        assert_raises(
            exc.DBAPIError,
            e.execute, select(['*']).select_from(text("nonexistent_table"))
        )

    def test_fails_on_nested(self):
        e = self._fixture(total_failures=1, close=False)

        conn = e.connect()
        trans = conn.begin()
        nest = conn.begin_nested()

        # the exception is propagated out because we don't support
        # replay when savepoint or twophase is in effect.
        assert_raises(
            exc.InterfaceError,
            conn.execute, select([literal_column("'BOOM'")])
        )


    def test_failure_autocommit_give_up_no_close(self):
        e = self._fixture(total_failures=4, close=False)

        self._play_transaction(e, False, True, False, False)

        eq_(
            self.assert_sql.mock_calls,
            self.boom_expected * 3
        )

    def test_failure_autocommit_succeed_no_close(self):
        e = self._fixture(total_failures=1, close=False)

        self._play_transaction(e, False, False, False, False)

        eq_(
            self.assert_sql.mock_calls,
            self.boom_expected * 2
        )

    def test_failure_replay_give_up_no_close(self):
        e = self._fixture(total_failures=4, close=False)

        self._play_transaction(e, True, True, True, False)

        eq_(
            self.assert_sql.mock_calls,
            self.expected_initial +
            self.boom_expected +
            self.expected_replay +
            self.boom_expected +
            self.expected_replay +
            self.boom_expected
        )

    def test_failure_replay_succeed_no_close(self):
        e = self._fixture(total_failures=1, close=False)

        self._play_transaction(e, True, False, True, False)

        eq_(
            self.assert_sql.mock_calls,
            self.expected_initial +
            self.boom_expected +
            self.expected_replay +
            self.boom_expected
        )

    def test_failure_autocommit_give_up_close(self):
        e = self._fixture(total_failures=4, close=True)
        self._play_transaction(e, False, True, False, True)

        eq_(
            self.assert_sql.mock_calls,
            self.boom_expected * 3
        )

    def test_failure_autocommit_succeed_close_two(self):
        e = self._fixture(total_failures=2, close=True)

        self._play_transaction(e, False, False, False, True)

        eq_(
            self.assert_sql.mock_calls,
            self.boom_expected * 3
        )

    def test_failure_autocommit_succeed_close_one(self):
        e = self._fixture(total_failures=1, close=True)

        self._play_transaction(e, False, False, False, True)

        eq_(
            self.assert_sql.mock_calls,
            self.boom_expected * 2
        )

    def test_failure_replay_give_up_close(self):
        e = self._fixture(total_failures=4, close=True)

        self._play_transaction(e, True, True, True, True)

        eq_(
            self.assert_sql.mock_calls,
            self.expected_initial +
            self.boom_expected +
            self.expected_replay +
            self.boom_expected +
            self.expected_replay +
            self.boom_expected
        )

    def test_failure_replay_succeed_close(self):
        e = self._fixture(total_failures=1, close=True)

        self._play_transaction(e, True, False, True, True)

        eq_(
            self.assert_sql.mock_calls,
            self.expected_initial +
            self.boom_expected +
            self.expected_replay +
            self.boom_expected
        )

# MARKMARK
    def test_fails_plus_fails_in_reconnect(self):
        e = self._fixture(total_failures=2, close=True,
                    total_reconnect_failures=1)

        self._play_transaction(e, True, False, True, True)

        eq_(
            self.assert_sql.mock_calls,
            self.expected_initial +
            self.boom_expected +
            self.expected_replay +
            self.boom_expected
        )


    def test_failure_replay_give_up_close_same_conn(self):
        e = self._fixture(total_failures=4, close=True, oneconn=True)

        self._play_transaction(e, True, True, True, True)

        eq_(
            self.assert_sql.mock_calls,
            self.expected_initial +
            self.boom_expected +
            self.expected_replay +
            self.boom_expected +
            self.expected_replay +
            self.boom_expected
        )

    def test_failure_replay_succeed_close_same_conn(self):
        e = self._fixture(total_failures=1, close=True, oneconn=True)

        self._play_transaction(e, True, False, True, True)

        eq_(
            self.assert_sql.mock_calls,
            self.expected_initial +
            self.boom_expected +
            self.expected_replay +
            self.boom_expected
        )

    def test_no_state_on_begin_prev_trans_cancelled(self):
        e = self._fixture(total_failures=2, close=True, oneconn=True)
        crud1 = self.statements["crud_1"]
        crud2 = self.statements["crud_2"]

        conn = e.connect()
        rec = conn.connection._connection_record
        trans = conn.begin()
        self.assert_sql.mock_calls[:] = []
        conn.execute(crud1[0], crud1[1])
        conn.execute(crud2[0], crud2[1])

        assert len(rec.info['replay_statements'])
        conn.close()

        conn = e.connect()
        assert rec is conn.connection._connection_record

        eq_(conn.info, {})
        eq_(rec.info, {})

        trans = conn.begin()
        eq_(conn.info, {'replay_statements': []})

    def test_no_state_on_begin_prev_trans_rollback(self):
        e = self._fixture(total_failures=2, close=True, oneconn=True)
        crud1 = self.statements["crud_1"]
        crud2 = self.statements["crud_2"]

        conn = e.connect()
        rec = conn.connection._connection_record
        trans = conn.begin()
        self.assert_sql.mock_calls[:] = []
        conn.execute(crud1[0], crud1[1])
        conn.execute(crud2[0], crud2[1])

        assert len(rec.info['replay_statements'])
        trans.rollback()

        assert rec is conn.connection._connection_record

        eq_(conn.info, {})
        eq_(rec.info, {})

        trans = conn.begin()
        eq_(conn.info, {'replay_statements': []})

    def test_no_state_on_begin_prev_trans_commit(self):
        e = self._fixture(total_failures=2, close=True, oneconn=True)
        crud1 = self.statements["crud_1"]
        crud2 = self.statements["crud_2"]

        conn = e.connect()
        rec = conn.connection._connection_record
        trans = conn.begin()
        self.assert_sql.mock_calls[:] = []
        conn.execute(crud1[0], crud1[1])
        conn.execute(crud2[0], crud2[1])

        assert len(rec.info['replay_statements'])
        trans.commit()

        assert rec is conn.connection._connection_record

        eq_(conn.info, {})
        eq_(rec.info, {})

        trans = conn.begin()
        eq_(conn.info, {'replay_statements': []})
