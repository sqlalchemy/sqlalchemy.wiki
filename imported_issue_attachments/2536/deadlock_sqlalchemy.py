#!/usr/bin/env python

import sys
import threading
import time

from sqlalchemy import create_engine, Column, Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker


# create table a (
#   id int not null auto_increment,
#   value int not null,
#   primary key (id)
# ) Type=InnoDB;
#
# create table b (
#   id int not null auto_increment,
#   value int not null,
#   primary key (id)
# ) Type=InnoDB;


Base = declarative_base()

class A(Base):
    __tablename__ = 'a'

    id = Column(Integer, primary_key=True)
    value = Column(Integer)

class B(Base):
    __tablename__ = 'b'

    id = Column(Integer, primary_key=True)
    value = Column(Integer)


engine = create_engine('mysql://root:root@localhost/test', echo=True)
Session = sessionmaker(bind=engine, autocommit=True)


def thread1():
    session = Session()

    with session.begin():
        session.query(A).\
                filter_by(id=1).\
                with_lockmode('update').\
                first()

        # Ensure thread2 executes selects
        time.sleep(1)

        if len(sys.argv) > 1 and sys.argv[1] == 'bad':
            session.query(B).\
                    filter(B.value.in_([1])).\
                    with_lockmode('update').\
                    first()
        else:
            session.query(B).\
                    filter_by(id=1).\
                    with_lockmode('update').\
                    first()

def thread2():
    session = Session()

    with session.begin():
        session.query(B).\
                filter_by(id=1).\
                with_lockmode('update').\
                first()

        session.query(A).\
                filter_by(id=1).\
                with_lockmode('update').\
                first()

t1 = threading.Thread(target=thread1)
t1.start()

t2 = threading.Thread(target=thread2)
t2.start()

t2.join()
t1.join()
