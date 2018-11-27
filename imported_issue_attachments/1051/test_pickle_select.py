from sqlalchemy import *
from sqlalchemy.orm import *

metadata = MetaData()

a_table = Table('a', metadata, 
    Column('pid', PickleType, primary_key=True),
)

b_table = Table('b', metadata,
    Column('id', Integer, primary_key=True),
    Column('a_pid', PickleType, ForeignKey("a.pid"))
)

metadata.bind = 'sqlite:///'
metadata.create_all()

class A(object):
    def __init__(self, pid):
        self.pid = pid

class B(object):
    def __init__(self, a):
        self.a = a

mapper(A, a_table)
mapper(B, b_table, properties={
    'a': relation(A, backref='bs'), 
})

session = create_session()
a1 = A(('test',))
b1 = B(a=a1)
b2 = B(a=a1)

session.save(a1)

session.flush()
session.clear()

metadata.bind.echo = True


a = session.query(A).one()
# manual query works
print "a1", repr(a1.pid)
assert len(b_table.select().where(b_table.c.a_pid == a1.pid).execute().fetchall())

assert a1.pid == a.pid

# another manual query works
print "a", repr(a.pid)
assert len(b_table.select().where(b_table.c.a_pid == ('test',)).execute().fetchall())

# but this fails?!?
assert len(b_table.select().where(b_table.c.a_pid == a.pid).execute().fetchall())

# fails too
assert len(a.bs) == 2

