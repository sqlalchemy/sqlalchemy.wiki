#!/usr/bin/env python
# This is a sqlalchemy sample code
#

import sqlalchemy;
from sqlalchemy import create_engine
from sqlalchemy import Table, Column, Integer, String, MetaData, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError


Base = declarative_base()

# Create engine
#connection='sqlite:////tmp/mytest.db'
connection = 'mysql://root:passw0rd@localhost/mytest'
engine = create_engine(connection, echo=True)

Session = sessionmaker(bind=engine)
print('-----------sqlalchemy version-----------')
print(sqlalchemy.__version__)

# Create one table
class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    name = Column(String(36))

    def __init__(self, id, name):
        self.id = id
        self.name = name
    def __repr__(self):
        return "<User('%d','%s')>" % (self.id, self.name)

Base.metadata.create_all(engine)


def clean():
    conn = engine.connect()
    result=conn.execute("delete from users")
    print(result.rowcount)

def get_all():
    print('-----------------------get all users-------------------')
    session4 = Session()
    for user in session4.query(User):
        print(user)

def test1():
    print('------------test1 ----------------')
    session1 = Session()
    user1 = User(1, 'user1')
    user2 = User(1, 'user2')
    try:
        with session1.begin(subtransactions=True):
            session1.add(user1)
            session1.add(user2)
    except IntegrityError:
         print('get IntegrityError1')
    get_all()

clean()
test1()
