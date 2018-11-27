#!/usr/bin/env python

from sqlalchemy import *
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relation

__author__ = 'jacobg23@pobox.com'

engine = create_engine("sqlite:///:memory:")
Session = sessionmaker(bind=engine)
Base = declarative_base()

class Parent(Base):
    __tablename__ = 'parent'
    parent_id = Column(Integer, primary_key=True)
    parent_name = Column(String, nullable=False)

class Child(Base):
    __tablename__ = 'child'
    child_id = Column(Integer, primary_key=True)
    parent_id = Column(String, nullable=False)
    child_name = Column(String, nullable=False)

# Perhaps naive way of setting up a one-to-one relation
Parent.child = relation(
    Child, 
    primaryjoin=Child.parent_id==Parent.parent_id,
    foreign_keys=[Child.parent_id, Parent.parent_id],
    # XXX comment next line out and everything'll work
    uselist=False,        
    # XXX OR comment out the next line and it'll work, too
    passive_updates=False,
    )

engine.echo = 'debug'
Base.metadata.bind = engine
Base.metadata.create_all()

s = Session()
planet = Parent(
    # XXX or just comment out the next line
    parent_id=23,
    parent_name="Joe")
s.add(planet)
s.flush()
