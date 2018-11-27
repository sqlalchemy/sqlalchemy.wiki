
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, backref
from sqlalchemy import (Column, Integer, Float, String, ForeignKey, DateTime,
                        ForeignKeyConstraint, UniqueConstraint, Enum)
from sqlalchemy.orm import subqueryload


engine = create_engine('sqlite:///loading_behaviour_bug.db', echo=True)
Session = sessionmaker(bind=engine)
session = Session()

Base = declarative_base()


# a simple tree structure parent, children, grandchildren

class A(Base):
    """parent"""
    __tablename__ = 'a'
    id = Column(Integer, primary_key=True)

class B(Base):
    """child"""
    __tablename__ = 'b'
    id = Column(Integer, primary_key=True)
    a_id = Column(Integer, ForeignKey('a.id'), nullable=False)
    a = relationship('A', backref=backref('bs', cascade='all, delete-orphan'))

class C(Base):
    """grandchild"""
    __tablename__ = 'c'
    id = Column(Integer, primary_key=True)
    b_id = Column(Integer, ForeignKey('b.id'), nullable=False)
    b = relationship('B', backref=backref('cs', cascade='all, delete-orphan'))



def setup():
    Base.metadata.create_all(engine)

    # simple tree of data - one root with 2 children, each with 2 more children
    # a1 - b1 - c1
    #  |   |  - c2
    #  |
    #  |- b2 - c3
    #      | - c4
    a = A()
    for _ in range(2):
        b = B(a=a)
        for _ in range(2):
            c = C(b=b)

    session.add(a)
    session.commit()



# query to eager load the whole tree (3 queries - 1 per level)
base_q = session.query(A).options(subqueryload('bs').subqueryload('cs'))


def test_expected1():
    session.rollback()
    # load the a the first time (should load everything)
    a = base_q.get(1)

def test_expected2():
    session.rollback()
    # put 'a' into the identity_map without before any eager loading
    a = session.query(A).get(1)

    # load the a the first time (should load everything)
    # eager loading works as expected here
    a = base_q.filter(A.id==1).one()

def test_unexpected():
    session.rollback()
    # put 'a' into the identity_map without before any eager loading
    a = session.query(A).get(1)

    # eager loading now ignored so traversing the relationships is inefficient
    a = base_q.get(1)

