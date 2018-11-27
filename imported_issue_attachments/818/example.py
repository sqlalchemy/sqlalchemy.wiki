from sqlalchemy import *
from sqlalchemy.orm import *

metadata = MetaData()

foos = Table('foos', metadata,
    Column('foo_id', Integer, primary_key=True),
    Column('name', Unicode, nullable=False)
)

bars = Table('bars', metadata,
    Column('bar_id', Integer, primary_key=True),
    Column('foo_id', Integer, ForeignKey('foos.foo_id'), nullable=False)
)

class Foo(object):
    def __init__(self, name):
        self.name = name
    
class Bar(object):
    def __init__(self, foo):
        self.foo = foo

mapper(Foo, foos, properties={
    'bars': dynamic_loader(Bar, backref='foo')
})
mapper(Bar, bars)

engine = create_engine('sqlite:///', echo=True)
metadata.create_all(engine)
sess = create_session(bind=engine)

foo = Foo(u'Foo')
sess.save(foo)
sess.flush()
print '\n\n----------------------------- Important output:'
print foo.bars.all()