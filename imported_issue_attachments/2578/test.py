#! /usr/bin/env python

from sqlalchemy import (create_engine, Column, Integer, ForeignKey, Sequence,
                        String)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import (sessionmaker, relation, backref, joinedload,
                            subqueryload)

engine = create_engine('sqlite://', echo=True)
Session = sessionmaker(bind=engine)
session = Session()

Base = declarative_base()

class A(Base):
    __tablename__ = 'a'

    id = Column(Integer, Sequence('a_seq'), primary_key=True)

class B(Base):
    __tablename__ = 'b'

    id = Column(Integer, Sequence('b_seq'), primary_key=True)

class C(A):
    __tablename__ = 'c'

    a_id = Column(Integer, ForeignKey('a.id'), primary_key=True)
    b_id = Column(Integer, ForeignKey('b.id'), primary_key=True)

A.bs = relation(B, secondary=C.__table__, backref=backref('as'))

Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

a = A()
session.add(a)
b = B()
session.add(b)
a.bs.append(b)
session.commit()

# This works
session.query(A).options(subqueryload('bs')).all()
# Backref joinedload works as well
session.query(B).options(joinedload('as')).all()
# This throws an exception
session.query(B).options(subqueryload('as')).all()
