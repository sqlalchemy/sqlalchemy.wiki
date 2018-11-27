#!/usr/bin/env python

# mapper test

from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.orm.interfaces import MapperExtension

engine = create_engine('sqlite://')
md = MetaData()
md.bind = engine

table = Table('test', md, Column('name', String, primary_key = True))
md.create_all()

class Value(object):
    def __init__(self, name): self.name = name


class Extension(MapperExtension):
    def before_insert(self, mapper, connection, instance):
        print 'before insert called'
        return EXT_PASS
    def get(self, query, *args, **kwargs):
        print 'get called'
        return 'something'

mapper(Value, table, extension = Extension())
session = sessionmaker(bind=engine)()
v = Value('something else')
session.save(v)
session.flush()

q = session.query(Value)
ret = q.get('something entirely else')
assert ret == 'something'
