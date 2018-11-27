# -*- coding: utf-8 -*-
"""
"""
from __future__ import absolute_import

import sqlalchemy as sa
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class A(Base):
    __tablename__ = 'A'
    id = sa.Column(sa.Integer, primary_key=True)
    typ = sa.Column(sa.Integer, nullable=False)
    __mapper_args__ = {'polymorphic_on': typ}
    b_id = sa.Column(sa.ForeignKey('B.id'), nullable=False)

class A1(A):
    __tablename__ = 'A1'
    __mapper_args__ = {'polymorphic_identity': 1}
    id = sa.Column(sa.ForeignKey(A.id), primary_key=True)

class A2(A):
    __tablename__ = 'A2'
    __mapper_args__ = {'polymorphic_identity': 2}
    id = sa.Column(sa.ForeignKey(A.id), primary_key=True)

class B(Base):
    __tablename__ = 'B'
    id = sa.Column(sa.Integer, primary_key=True)
    a1s = sa.orm.relationship(A1)
    a2s = sa.orm.relationship(A2)

engine = sa.create_engine('sqlite:///', echo=True)
Base.metadata.create_all(engine)

Session = sa.orm.sessionmaker(bind=engine)
sess = Session()

b2 = B(a2s=[A2()])
sess.add(b2)

q1 = sess.query(B).join(B.a1s)
q2 = sess.query(B).join(B.a2s)

assert q2.all() == [b2]                 # passes
assert q1.all() == []                   # passes
assert q1.union(q2).all() == [b2]       # fails
