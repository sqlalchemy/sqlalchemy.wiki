#! /usr/bin/env python

import sys

from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relation
from sqlalchemy.inspection import inspect

engine = create_engine('sqlite://', echo=True)
Session = sessionmaker(bind=engine)
session = Session()


Base = declarative_base()

class A(Base):
    __tablename__ = 'a'
    id = Column(Integer, primary_key=True)


class B(Base):
    __tablename__ = 'b'
    id = Column(Integer, primary_key=True)
    a_id = Column(Integer, ForeignKey(A.id))
    a = relation(A)


Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

a = A()
session.add(a)

b = B(a=a)
session.add(b)

session.flush()

# The following works with synchronize_session='fetch', but not with 'evaluate'.
# Using filter_by(a_id=a.id) also makes 'evaluate' work.
session.query(B).filter_by(a=a).delete(synchronize_session='evaluate')
assert inspect(b).deleted
