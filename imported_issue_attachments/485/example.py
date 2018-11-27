from sqlalchemy import *

engine = create_engine("sqlite://")
metadata = BoundMetaData(engine)
session = create_session(engine)

foo_table = Table('foo', metadata, Column('id', Integer, primary_key=True))
bar_table = Table('bar', metadata, Column('id', Integer, primary_key=True),
        Column('foo_id', Integer, ForeignKey('foo.id')))
metadata.create_all()
class Foo(object):
    pass
class Bar(object):
    pass

mapper(Bar, bar_table)
mapper(Foo, foo_table, properties={
    '_bar': relation(Bar),
    'bar': synonym('bar')
    })

engine.echo = True
print "using synonym..."
foos = session.query(Foo).options(eagerload('bar')).select()
print
print "using actual property..."
foos = session.query(Foo).options(eagerload('_bar')).select()
