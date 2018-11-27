from sqlalchemy import *
import sqlalchemy
import pkg_resources; pkg_resources.require('MySQL-python') # jek's priv. hell
import threading, sys

#dburi = 'mysql://jek@/test?unix_socket=/var/tmp/mysql.sock'
dburi = 'postgres://jek@/test'

thread_count = len(sys.argv) > 1 and int(sys.argv[1]) or 20
pool_size = 5
max_overflow = 10
pool_timeout = 30

###
engine = create_engine(dburi, pool_size=pool_size,
                       pool_timeout=pool_timeout,
                       max_overflow=max_overflow)
meta = BoundMetaData(engine)
table = Table('foo', meta,
              Column('id', Integer, primary_key=True),
              Column('thing', String))
meta.create_all()
pool_ = engine.connection_provider._pool
overflew = []

def whammy():
    for i in range(10):
        try:
            con = engine.connect()
            con.execute(table.select()).fetchone()
            overflew.append(pool_.overflow())
            con.close()
        except:
            # ignore full pool exceptions
            pass

def stress():
    del overflew[:]

    print "Overflow requested: %s" % max_overflow

    threads = []
    for i in xrange(thread_count):
        th = threading.Thread(target=whammy)
        th.start()
        threads.append(th)
    for th in threads:
        th.join()

    if max(overflew) > max_overflow: print "DING"
    print "Overflow reached: %s" % max(overflew)

stress()

