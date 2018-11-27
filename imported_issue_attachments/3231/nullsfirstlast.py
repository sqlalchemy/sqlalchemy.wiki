#!/usr/bin/python
# -*- coding: utf-8 -*-

from sqlalchemy import *
from sqlalchemy.sql.expression import nullsfirst
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Foo(Base):

    __tablename__ = 'foo'

    foo_id = Column(Integer, primary_key=True)

    bar = Column(Integer, nullable=True)

    def __repr__(self):
        return "Foo(foo_id={0!r}, bar={1!r})".format(self.foo_id, self.bar)


engine = create_engine('sqlite:///:memory:')
metadata = Base.metadata
metadata.create_all(engine)
DBSession = sessionmaker(bind=engine)()

DBSession.add(Foo())
DBSession.add(Foo(bar=5))
DBSession.add(Foo(bar=2))

DBSession.flush()

# any of the following don't work with sqlite
query = DBSession.query(Foo).order_by(nullsfirst(asc(Foo.bar)))
#query = DBSession.query(Foo).order_by(asc(nullsfirst(Foo.bar)))

print "\n".join(unicode(x) for x in query)
