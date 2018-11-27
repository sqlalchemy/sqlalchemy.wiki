import random
import time

from sqlalchemy import exc


import signal
import threading
import traceback


def do_work(engine):
    conn = engine.connect()
    while True:
        try:
            print("working...")
            result = conn.execute("select 1")
            result.scalar()
            with conn.begin():
                result = conn.execute(
                    "select sleep(%s)", (random.random() * 2, ))
                time.sleep(random.random())
                result.fetchall()[0]

                for i in range(10):
                    conn.execute(
                        "insert into stuff (data) values (%s)",
                        (("some_data_%f" % random.random()), )
                    )
        except exc.DBAPIError as err:
            print("DBAPI error occurred, SQLA should "
                  "invalidate the connection: %s" % err)
            traceback.print_exc()
            conn.invalidate()
        except BaseException as err:
            print("totally unexpected error occurred: %r" % err)
            conn.invalidate()


def do_signal():
    time.sleep(2)
    while True:
        time.sleep(random.random())
        signal.alarm(1)
        time.sleep(1)


if __name__ == '__main__':

    from sqlalchemy import create_engine, pool
    engine = create_engine(
        "mysql+pymysql://scott:tiger@127.0.0.1/test",
#        poolclass=pool.NullPool)  # even w/ nullpool, because we
                                   # don't invalidate the connection,
                                   # the rollback() still throws
                                   # "out of sync" errors
        pool_size=5, max_overflow=0)

    conn = engine.connect()
    conn.execute("drop table if exists stuff")
    conn.execute(
        "create table stuff(id integer primary key auto_increment, "
        "data varchar(200))")
    conn.close()

    def handler(signum, frame):
        print 'Signal handler called with signal', signum
        raise KeyboardInterrupt("hoho")

    signal.signal(signal.SIGALRM, handler)

    thread = threading.Thread(target=do_signal)
    thread.start()

    while True:
        try:
            do_work(engine)
        except KeyboardInterrupt:
            print("keyboard interrupt all the way on the outside")


