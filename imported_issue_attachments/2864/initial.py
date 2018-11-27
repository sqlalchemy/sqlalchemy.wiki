#! /usr/bin/env python

import logging
from sqlalchemy import *
from sqlalchemy.exc import DBAPIError
from sqlalchemy.dialects import registry, oracle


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
