#!/usr/bin/env python

import sys

from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import aliased, contains_eager
from sqlalchemy.ext.declarative import declarative_base

from sqlalchemy.engine import create_engine
from sqlalchemy.orm.session import sessionmaker
from sqlalchemy.pool import NullPool
from sqlalchemy.orm import relationship

from contextlib import contextmanager

Base = declarative_base()

pg_uri = 'postgresql://test:test@localhost:5432/test'


def get_engine():
        return create_engine(pg_uri, poolclass=NullPool)


@contextmanager
def new_session():
    session_class = sessionmaker(bind=get_engine())
    session = session_class()
    try:
        yield session
        session.commit()
    except:
        try:
            session.rollback()
        except Exception as e:
            sys.stderr.write("Unexpected exception when rolling back transaction: %s\n" % str(e))
        raise


class Parent(Base):
    __tablename__ = 'parent'

    def __init__(self, i,n, parent):
        super(Parent, self).__init__(id=i, name=n, parent=parent)

    id = Column(Integer, primary_key=True)
    name = Column(String)
    parent_id = Column(ForeignKey(u'parent.id'))
    parent = relationship(u'Parent', remote_side=[id], lazy="raise")

    def __str__(self):
        return "Parent(%s, %s, child of %s)" % (self.id, self.name, self.parent_id)


def prepare():
    print ("delete from")
    Base.metadata.drop_all(get_engine())

    print ("create_all")
    Base.metadata.create_all(get_engine())

    with new_session() as session:
        p1 = Parent(1, 'p1', None)
        p2 = Parent(2, 'p2', None)
        p1.parent = p2
        session.add(p1)
        session.add(p2)


def test_eager():
    with new_session() as session:
        al  = aliased(Parent)
        query = session.query(Parent)
        query = query.outerjoin(al, Parent.parent).options(contains_eager(Parent.parent, alias=al))
        print query
        for p in query.order_by(Parent.id):
            try:
                print p, " has parent: ", p.parent
            except Exception as e:
                print " ------- ERR:", e

prepare()

test_eager()
