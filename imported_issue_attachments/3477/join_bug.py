#!/usr/bin/env python
#
# -*- coding: utf-8 -*-
__author__ = 'Michal.Szczepanski'

from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, scoped_session, aliased
from sqlalchemy.sql import label
from sqlalchemy import create_engine, desc
from sqlalchemy import Column, Integer, String, DateTime

from datetime import datetime
import os, sqlalchemy

Base = declarative_base()


class DBConnector():
    def __init__(self, path):
        self.path = path
        self.engine = create_engine(path, echo=False, echo_pool=True)
        self.session = scoped_session(sessionmaker(bind=self.engine, autocommit=False))
        # create tables
        Base.metadata.create_all(self.engine)

class A(Base):
    __tablename__ = 'a'

    id = Column(Integer, primary_key=True)
    join_1 = Column(String, nullable=False)
    date = Column(DateTime)

class B(Base):
    __tablename__ = 'b'

    id = Column(Integer, primary_key=True)
    join_1 = Column(String(length=32), nullable=False)

    int1 = Column(Integer, nullable=False)
    int2 = Column(Integer, nullable=False)

class C(Base):
    __tablename__ = 'c'

    id = Column(Integer, primary_key=True)

    name = Column(String(length=32), nullable=False)


class Scaffold():
    def __init__(self, db, result_rows=1):
        self.db = db
        self.magic = result_rows*10

    def put(self):
        sess = self.db.session()
        try:
            c1 = C()
            c1.name = 'aaa'
            c2 = C()
            c2.name = 'bbb'
            sess.add(c1)
            sess.add(c2)
            sess.commit()
            for i in range(0, 100):
                a = A()
                a.date = datetime.now()
                a.join_1 = 'test%d' % (i%self.magic)
                b = B()
                b.join_1 = 'test%d' % (i%self.magic)
                b.int1 = c1.id
                b.int2 = c2.id
                sess.add(a)
                sess.add(b)
                sess.commit()
        finally:
            sess.close()

class TestBug():
    def __init__(self, db):
        self.db = db
        sess = db.session()
        try:
            page = 0

            i1 = aliased(C)
            i2 = aliased(C)
            query = sess.query(A, label('i1_info', i1.name), label('i2_info', i2.name)) \
                .join(B, B.join_1 == A.join_1) \
                .outerjoin(i1, B.int1 == i1.id) \
                .outerjoin(i2, B.int2 == i2.id) \
                .filter(B.join_1 == A.join_1) \
                .order_by(desc(A.date))
            query2 = query.offset(10*int(page)).limit(10)
            i = 0
            for one in query2:
                i += 1
            print("bugged result : %d" % i)
        finally:
            sess.close()

class Workaround():
    def __init__(self, db):
        self.db = db
        sess = db.session()
        try:
            page = 0

            i1 = aliased(C)
            i2 = aliased(C)
            query = sess.query(A, B.id, label('i1_info', i1.name), label('i2_info', i2.name)) \
                .join(B, B.join_1 == A.join_1) \
                .outerjoin(i1, B.int1 == i1.id) \
                .outerjoin(i2, B.int2 == i2.id) \
                .filter(B.join_1 == A.join_1) \
                .order_by(desc(A.date))
            query2 = query.offset(10*int(page)).limit(10)
            i = 0
            for one in query2:
                i += 1
            print("correct result : %d" % i)
        finally:
            sess.close()

def start():
    print(sqlalchemy.__version__ )
    db = DBConnector('sqlite:///test.db')
    s = Scaffold(db, result_rows=2)
    s.put()
    t1 = TestBug(db)
    t2 = Workaround(db)
    os.remove('test.db')

if __name__ == '__main__':
    start()