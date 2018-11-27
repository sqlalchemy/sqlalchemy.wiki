from sqlalchemy import *
from sqlalchemy.orm import mapper, relation, create_session #sessionmaker

engine = create_engine('sqlite:///', echo=True)
metadata = MetaData(engine)

class A(object):
   def __init__(self, **kwargs):
       for key, value in kwargs.items():
            setattr(self, key, value)

class B(A):
    pass

class C(B):
    pass

_a_table = Table('a', metadata,
   Column('id', Integer, primary_key=True),
   Column('data1', String)
)

_b_table = Table('b', metadata,
   Column('a_id', Integer, ForeignKey('a.id'), primary_key=True),
   Column('data2', String)
)

_c_table = Table('c', metadata,
#   Column('a_id', Integer, ForeignKey('b.a_id'), primary_key=True), #works
   Column('b_a_id', Integer, ForeignKey('b.a_id'), primary_key=True),
   Column('data3', String)
)

mapper(A, _a_table)
mapper(B, _b_table, inherits=A, 
       inherit_condition=_b_table.c.a_id==_a_table.c.id)
mapper(C, _c_table, inherits=B, 
       inherit_condition=_c_table.c.b_a_id==_b_table.c.a_id)

metadata.create_all()

#Session = sessionmaker()
session = create_session()

a = A(data1='a1')
session.save(a)

b = B(data1='b1', data2='b2')
session.save(b)

c = C(data1='c1', data2='c2', data3='c3')
session.save(c)

session.flush()
session.clear()

assert len(session.query(A).all()) == 3
assert len(session.query(B).all()) == 2
assert len(session.query(C).all()) == 1

