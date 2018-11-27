#! /usr/bin/env python

from sqlalchemy import create_engine, Column, Integer, String, Sequence, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import (sessionmaker, relation, with_polymorphic,
                            contains_eager)

engine = create_engine('sqlite://', echo=True)
Session = sessionmaker(bind=engine)
session = Session()

Base = declarative_base()

class A(Base):
    __tablename__ = 'a'

    id = Column(Integer, Sequence('a_id_seq'), primary_key=True)
    type = Column(String)

    __mapper_args__ = {'polymorphic_on': type}

class B(A):
    __tablename__ = 'b'

    id = Column(Integer, ForeignKey(A.id), primary_key=True)
    prop = Column(Integer)

    __mapper_args__ = {'polymorphic_identity': 'b'}

class C(Base):
    __tablename__ = 'c'

    id = Column(Integer, Sequence('c_id_seq'), primary_key=True)
    a_id = Column(Integer, ForeignKey('a.id'), nullable=False)

    a = relation(A)

Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

b = B(prop=0)
c = C(a=b)
session.add(b)
session.add(c)
session.commit()

A_Alias = with_polymorphic(A, [B])

q = session.query(C)
q = q.join(A_Alias)
q = q.options(contains_eager('a'))

result = q.all()

# Should not generate an extra query, but it does
result[0].a.prop
