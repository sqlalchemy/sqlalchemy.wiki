from sqlalchemy import *
from sqlalchemy.orm import *

db = create_engine('sqlite:///:memory:')
meta = MetaData()

t_blah = Table('blah', meta,
    Column('id', Integer, primary_key=True),
    Column('foo', String(255), default='ZOOP'),
    Column('bar', DateTime, default=func.now()),
    Column('baz', Integer),
)

class Blah (object): pass

mapper(Blah, t_blah)

def test():
    try:
        Blah.id
        Blah.foo
        Blah.bar
        Blah.baz
    except AttributeError:
        print 'oh noes!'
    else:
        print 'otay'

test()
Blah()
test()