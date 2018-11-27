import pymysql as dbapi
#import MySQLdb as dbapi  # similar errors w/ mysqlclient too
import random
import time

import signal
import threading
import traceback

def connect():
    return dbapi.connect(
        user="scott", passwd="tiger", host="127.0.0.1", db="test")


def do_work():
    conn = connect()
    while True:
        try:
            print("Working...")
            cursor = conn.cursor()
            for i in range(10):
                cursor.execute(
                    "insert into stuff (data) values (%s)",
                    (("some_data_%f" % random.random()), )
                )
            cursor.close()

            cursor = conn.cursor()
            cursor.execute("select sleep(%s)", (random.random(), ))
            if cursor.description is None:
                print("got a none cursor.description")
            cursor.fetchall()
            cursor.close()
            conn.rollback()
            time.sleep(random.random())
        except dbapi.Error as err:
            print("error occurred, invalidating connection: %s" % err)
            traceback.print_exc()
            try:
                conn.rollback()
                conn.close()
            except Exception as err:
                print(
                    "Exception trying to rollback during "
                    "Error handler: %s" % err)
            conn = connect()
        except KeyboardInterrupt:
            print("keyboard interrupt")
        except Exception as err:
            print("totally unexpected error occurred: %r" % err)


def do_signal():
    time.sleep(2)
    while True:
        time.sleep(random.random())
        signal.alarm(1)
        time.sleep(1)


if __name__ == '__main__':

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("drop table if exists stuff")
    cursor.execute(
        "create table stuff(id integer primary key auto_increment, "
        "data varchar(200))")
    cursor.close()
    conn.commit()

    def handler(signum, frame):
        print 'Signal handler called with signal', signum
        raise KeyboardInterrupt("hoho")

    signal.signal(signal.SIGALRM, handler)

    thread = threading.Thread(target=do_signal)
    thread.start()

    while True:
        try:
            do_work()
        except KeyboardInterrupt:
            print("keyboard interrupt all the way on the outside")


