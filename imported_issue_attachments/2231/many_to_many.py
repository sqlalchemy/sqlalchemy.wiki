#! /usr/bin/env python

from sqlalchemy import create_engine, Column, Integer, MetaData, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relation
from sqlalchemy.sql import or_

engine = create_engine('sqlite://', echo=True)
Session = sessionmaker(bind=engine)
session = Session()

Base = declarative_base()

class Prop(Base):
    __tablename__ = "prop"

    id = Column(Integer, primary_key=True)


class A(Base):
    __tablename__ = "a"

    id = Column(Integer, primary_key=True)


class AProp(Base):
    __tablename__ = "a_prop"

    a_id = Column(Integer, ForeignKey("a.id"), primary_key=True)
    prop_id = Column(Integer, ForeignKey("prop.id"), primary_key=True)


class B(Base):
    __tablename__ = "b"

    id = Column(Integer, primary_key=True)
    a_id = Column(Integer, ForeignKey("a.id"), nullable=False)

    a = relation(A)


class BProp(Base):
    __tablename__ = "b_prop"

    b_id = Column(Integer, ForeignKey("b.id"), primary_key=True)
    prop_id = Column(Integer, ForeignKey("prop.id"), primary_key=True)


A.props = relation(Prop, secondary=AProp.__table__)
B.props = relation(Prop, secondary=BProp.__table__)

Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

a = A()
b = B(a=a)
p = Prop()
b.props.append(p)

session.add_all([a, b, p])
session.flush()

q = session.query(B).join(A).filter(or_(A.props.contains(p),
                                        B.props.contains(p)))
assert(len(q.all()) == 1)
