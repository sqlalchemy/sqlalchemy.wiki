# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
#
# Use this file to build your own SSCCE
# SSCCE = Short, Self Contained, Correct (Compatible) Example
# see http://sscce.org/
#
# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -


# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# Standard imports

import sqlalchemy
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import deferred, class_mapper
from sqlalchemy import Integer, String, Text, Binary, Column, ForeignKey, DateTime
from sqlalchemy import inspect
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import relationship
from sqlalchemy.orm import joinedload, subqueryload

import random

# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# You probably don't need to overwrite this
Base = declarative_base()


# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# Define some models that inherit from Base

class Foo(Base):
    __tablename__ = 'foo'
    id = Column(Integer, primary_key=True)
    payload = Column(Integer)

class Bar(Base):
    __tablename__ = 'bar'
    id = Column(Integer, primary_key=True)
    payload = Column(Integer)

class Foo2Bar(Base):
    __tablename__ = 'foo_2_bar'
    id = Column(Integer, primary_key=True)
    id_foo = Column(Integer, ForeignKey("foo.id"))
    id_bar = Column(Integer, ForeignKey("bar.id"))
    payload = Column(Integer)

    foo = sqlalchemy.orm.relationship("Foo")
    bar = sqlalchemy.orm.relationship("Bar")



# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# we'll use sqlite+memory to handle this
# if your issue is backend specific, then the engine will need to be different

engine = create_engine("sqlite://", echo=True)
# engine = create_engine('postgresql://test_sq:test_sq@localhost/test_sq', echo=False)
"""
postgres=# create database test_sq with owner test_sq;
ERROR:  role "test_sq" does not exist
postgres=# create user test_sq with password 'test_sq';
CREATE ROLE
postgres=# create database test_sq with owner test_sq;
CREATE DATABASE
postgres=# \q
iPoodd:~ jvanasco$ psql -Utest_sq test_sq
"""
Base.metadata.create_all(engine)


# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# you shouldn't change these 2 line

sessionFactory = sessionmaker(bind=engine)
s = sessionFactory()


# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# Start your example here:

total_Foos = 1000
total_Bars = 50

if True:

    # this is messy, BUT
    # let's just make a huge list and generator
    # this one is 32000, which will allow each foo to have 3 bars.
    # random.seed(1) ensures the same ordering
    bar_ids = range(1, total_Bars+1)
    bar_assignments = bar_ids[:]
    bar_assignments.extend(bar_assignments)    
    bar_assignments.extend(bar_assignments)    
    bar_assignments.extend(bar_assignments)    
    bar_assignments.extend(bar_assignments)    
    bar_assignments.extend(bar_assignments)    
    bar_assignments.extend(bar_assignments)    
    random.seed(1)
    random.shuffle(bar_assignments)
    bar_assignments_generator = (x for x in bar_assignments)


    # 1. make a bunch of Bars.
    for i in range(1, total_Bars+1):
        b = Bar(id=i, payload=i+200)
        s.add(b)
    s.flush()

    # 2. make a bunch of Foos...
    for i in range(1, total_Foos+1):
        f = Foo(id=i, payload=i+100)
        s.add(f)

        # 3. but each foo gets 3 Foo2Bars
        for j in range(0, 3):
            f2b = Foo2Bar(id_foo=i,
                          id_bar=bar_assignments_generator.next(),
                          payload=j)
            s.add(f2b)
        s.flush()

    s.commit()

inspect_ids = (23, )

for id_bar in inspect_ids:
    print "Inpecing  %s" % id_bar
    loaded = s.query(Foo2Bar)\
            .options(subqueryload('bar'))\
            .filter(Foo2Bar.id_bar == 23)\
            .order_by(Foo2Bar.id_bar.asc())\
            .limit(10)\
            .offset(20)\
            .all()
    print "- found %s" % len(loaded)
    for f2b in loaded:
        if not f2b.bar:
            print "- missing bar on Foo2Bar(%s,%s)" % (f2b.id_foo, f2b.id_bar)
