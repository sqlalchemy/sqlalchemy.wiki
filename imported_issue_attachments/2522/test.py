#! /usr/bin/env python

import sys
import threading
from time import sleep
import logging

from sqlalchemy import create_engine, Column, Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, scoped_session

logging.basicConfig(stream=sys.stderr)
logging.getLogger('sqlalchemy.pool').setLevel(logging.DEBUG)

if len(sys.argv) < 2:
    raise SystemExit("Usage: %s <DSN>" % sys.argv[0])

engine = create_engine(sys.argv[1], pool_size=3, max_overflow=0,
                       pool_timeout=None)
Session = scoped_session(sessionmaker(bind=engine))

Base = declarative_base()


class Dummy(Base):
    __tablename__ = "dummy"
    id = Column(Integer, primary_key=True)


class Worker(threading.Thread):
    def run(self):
        session = Session()
        print "%s started" % self.getName()
        try:
            while True:
                # Make sure the thread is busy
                session.query(Dummy).all()
        except:
            pass
        print "%s shutting down" % self.getName()


Base.metadata.create_all(engine, checkfirst=True)

for i in range(10):
    Worker().start()
    sleep(0.2)

print """
Workers are running, shut the database down. You should see the app remain
hanging because some threads fail to notice that the DB is gone.
"""
