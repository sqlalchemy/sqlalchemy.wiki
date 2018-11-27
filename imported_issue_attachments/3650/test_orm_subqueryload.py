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

DATABASE = 'postgresql'  # run as sqlite or postgres.  if doing postgres, use `postgres+first` for first run
if DATABASE == 'sqlite':
    CREATE_DATA = True
    engine = create_engine("sqlite://", echo=True)
elif DATABASE == 'postgresql':
    engine = create_engine('postgresql://test_sq:test_sq@localhost/test_sq', echo=False)
    CREATE_DATA = False
elif DATABASE == 'postgresql+first':
    # use on first run.
    engine = create_engine('postgresql://test_sq:test_sq@localhost/test_sq', echo=False)
    CREATE_DATA = True
else: 
    raise ValueError("typo in CREATE_DATA")
    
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

total_Foos = 10000
total_Bars = 500

if CREATE_DATA:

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

# inspect_ids = range(1, total_Foos+1)
# these should be the problematic ones in the dataset
inspect_ids = [85,369,898,1022,1036,1041,1301,1399,1407,1535,1550,1605,1655,1662,1729,1785,1855,1864,2032,2502,2585,2650,2992,3590,3716,3842,4080,4421,4495,4505,4721,4749,5074,5197,5255,5285,5345,5605,5925,5947,6049,6210,6228,6298,6389,6708,6733,6750,6789,6985,6998,8273,8840,8924,9254,9310,9414,9461,9624,9653,9668,9873,9885,9972]

q_results = []
for id_inspect in inspect_ids:
    queue_log = []
    queue_log.append("Inspecting  %s" % id_inspect)
    loaded = s.query(Foo2Bar)\
            .options(subqueryload('bar'))\
            .filter(Foo2Bar.id_foo == id_inspect)\
            .order_by(Foo2Bar.id_bar.asc())\
            .limit(10)\
            .offset(2)\
            .all()
    queue_log.append( "- found %s" % len(loaded))
    for f2b in loaded:
        if not f2b.bar:
            queue_log.append( "- missing bar on Foo2Bar(%s,%s)" % (f2b.id_foo, f2b.id_bar))
            print queue_log
            q_results.append(queue_log)
print q_results
