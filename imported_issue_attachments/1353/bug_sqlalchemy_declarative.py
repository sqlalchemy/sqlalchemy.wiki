#!/usr/bin/env python

from sqlalchemy.orm import scoped_session, sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import create_engine, Column, ForeignKey
from sqlalchemy.types import Integer
from sqlalchemy.orm import relation

maker = sessionmaker(autoflush=True, autocommit=False)
DBSession = scoped_session(maker)

DeclarativeBase = declarative_base()
metadata = DeclarativeBase.metadata

engine = create_engine('sqlite:///:memory:')
DBSession.configure(bind=engine)
metadata.bind = engine

class A(DeclarativeBase):
    __tablename__ = 'a'
    id = Column(Integer, autoincrement=True, primary_key=True)

    def __repr__(self):
        return "<A #%d>" % self.id

class B(DeclarativeBase):
    __tablename__ = 'b'
    id = Column(Integer, autoincrement=True, primary_key=True)
    id_a = Column(Integer, ForeignKey(A.id))
    a = relation(A, backref='bs')

    def __repr__(self):
        return "<B #%d(%s)>" % (self.id, self.a)

print metadata.tables
