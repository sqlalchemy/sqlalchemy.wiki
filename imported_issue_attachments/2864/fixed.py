#! /usr/bin/env python

import logging
from sqlalchemy import *
from sqlalchemy.exc import DBAPIError
from sqlalchemy.dialects import registry, oracle


class MyOracleDialect(oracle.cx_oracle.OracleDialect_cx_oracle):

    def is_disconnect(self, e, connection, cursor):
        error, = e.args
        if isinstance(e, self.dbapi.InterfaceError):
            return "not connected" in str(e)
        elif hasattr(error, 'code'):
            # logging.info("MyOracleDialect.is_disconnect: ORA-%s", error.code)
            # ORA-00028: your session has been killed
            # ORA-03114: not connected to ORACLE
            # ORA-03113: end-of-file on communication channel
            # ORA-03135: connection lost contact
            # ORA-01033: ORACLE initialization or shutdown in progress
            # ORA-02396: exceeded maximum idle time, please connect again
            # TODO: Others ?
            return error.code in (28, 3114, 3113, 3135, 1033, 2396)
        else:
            return False

registry.register("oracle", __name__, "MyOracleDialect")

demo_query = "select 42 from dual"

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    engine = create_engine("oracle://loco_tl:loco_tl@loco_tl")
    print "Running a query from a fresh engine:"
    print "SQL: %r -> %r" % (demo_query, engine.execute(demo_query).scalar())

    print "Status of the connection pool: %s" % engine.pool.status()
    print "Press enter after connection was sniped by Oracle."
    raw_input()

    try:
        print "Running the query from the same engine:"
        print "SQL: %r -> %r" % (demo_query, engine.execute(demo_query).scalar())
    except DBAPIError, e:
        if not e.connection_invalidated:
            raise
        print "Connection was invalidated, retrying:"
        print "SQL: %r -> %r" % (demo_query, engine.execute(demo_query).scalar())

