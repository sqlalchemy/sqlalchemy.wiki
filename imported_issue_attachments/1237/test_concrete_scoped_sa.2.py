from sqlalchemy import *
from sqlalchemy.orm import *

metadata = MetaData()
metadata.bind = 'sqlite:///'

Session = sessionmaker()

a_table = Table('a', metadata,
    Column('id', Integer, primary_key=True),
    Column('some_c_id', Integer, ForeignKey('c.id'))
)
b_table = Table('b', metadata,
    Column('id', Integer, primary_key=True),
    Column('some_c_id', Integer, ForeignKey('c.id'))
)
c_table = Table('c', metadata,
    Column('id', Integer, primary_key=True)
)

metadata.create_all()

class A(object):
    pass

class B(A):
    pass

class C(object):
    pass

pjoin = polymorphic_union({
    'a': a_table,
    'b': b_table
}, 'type', 'pjoin')

a_m = mapper(A, a_table,
             with_polymorphic=('*', pjoin),
             polymorphic_on=pjoin.c.type,
             polymorphic_identity='a')
a_m.add_property('some_c', relation(C, backref='many_a'))
b_m = mapper(B, b_table,
             inherits=a_m, concrete=True,
             polymorphic_identity='b')
c_m = mapper(C, c_table)

session = Session()
b1 = B()
session.add(b1) # <--- instrument b1.some_c even if it shouldn't
b1.some_c = C()

