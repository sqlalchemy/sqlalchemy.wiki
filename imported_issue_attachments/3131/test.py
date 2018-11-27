#! /usr/bin/env python

from sqlalchemy import create_engine, Column, Integer, String, Sequence, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relation, joinedload

engine = create_engine('sqlite://', echo=True)
Session = sessionmaker(bind=engine)
session = Session()

Base = declarative_base()

class A(Base):
    __tablename__ = 'a'

    id = Column(Integer, Sequence('a_id_seq'), primary_key=True)

class B(Base):
    __tablename__ = 'b'

    id = Column(Integer, Sequence('b_id_seq'), primary_key=True)

class C(Base):
    __tablename__ = 'c'

    id = Column(Integer, Sequence('c_id_seq'), primary_key=True)
    a_id = Column(Integer, ForeignKey('a.id'), nullable=False)
    b_id = Column(Integer, ForeignKey('b.id'), nullable=True)

    b = relation(B)
    a = relation(A, innerjoin=True)

class D(Base):
    __tablename__ = 'd'

    id = Column(Integer, Sequence('d_id_seq'), primary_key=True)
    a_id = Column(Integer, ForeignKey('a.id'), nullable=False)
    b_id = Column(Integer, ForeignKey('b.id'), nullable=True)

    a = relation(A, innerjoin=True)
    b = relation(B)

Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

a = A()
b = B()
c = C(a=a, b=b)
d = D(a=a, b=b)
session.add_all([a, b, c, d])
session.commit()

session.query(C).options(joinedload('a'), joinedload('b')).all()
session.query(D).options(joinedload('a'), joinedload('b')).all()
