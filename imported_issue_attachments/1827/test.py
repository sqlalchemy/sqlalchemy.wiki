from sqlalchemy import *
from sqlalchemy.orm import *

m = MetaData()
t1 = Table('t1',
    m,
    Column('id', Integer, primary_key=True),
    Column('t2_id', Integer)
)

t2 = Table('t2',
    m,
    Column('id', Integer, primary_key=True)
)


class A(object):pass
class B(object):pass

mapper(A, t1)
mapper(B, t2)

m.bind = 'sqlite:///'
m.create_all()
session = create_session()

a1 = A()
a1.t2_id = 1
a2 = A()
a2.t2_id = 1
b1 = B()
b1.id = 1

session.add_all((a1, a2, b1))
session.flush()

t1.columns['t2_id'].append_foreign_key(ForeignKey('t2.id'))
t2.columns['id'].append_foreign_key(ForeignKey('t1.t2_id'))

class_mapper(A).add_property("t2s", relationship(B, primaryjoin=A.t2_id==B.id, lazy=False))
class_mapper(B).add_property("t1s", relationship(A, primaryjoin=B.id==A.t2_id, lazy=False))

b = session.query(B).one()

b_t1s = b.t1s

print len(b_t1s)
