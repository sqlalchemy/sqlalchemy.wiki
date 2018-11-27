from sqlalchemy import *
from sqlalchemy.orm import *

metadata = MetaData()

foos = Table('foos', metadata,
    Column('foo_id', Integer, primary_key=True),
    Column('name', Unicode, nullable=False)
)

bars = Table('bars', metadata,
    Column('bar_id', Integer, primary_key=True),
    Column('foo_id', Integer, ForeignKey('foos.foo_id'), nullable=False),
    Column('name', Unicode, nullable=False)
)

foo_bars = Table('foo_bars', metadata,
    Column('foo_id', Integer, ForeignKey('foos.foo_id'), primary_key=True, nullable=False),
    Column('bar_id', Integer, ForeignKey('bars.bar_id'), primary_key=True, nullable=False)
)

class Foo(object):
    def __init__(self, name):
        self.name = name

class Bar(object):
    def __init__(self, name):
        self.name = name

engine = create_engine('sqlite:///', echo=True)
metadata.create_all(engine)
sess = create_session(bind=engine, autoflush=True, transactional=True)

mapper(Foo, foos)

mapper(Bar, bars, properties={
    'foos': relation(Foo, lazy='dynamic', secondary=foo_bars, backref=backref('bars', lazy='dynamic'))
})

f = Foo(u'foo')
b = Bar(u'bar')
sess.save(f)
sess.save(b)
f.bars.append(b)
sess.flush()