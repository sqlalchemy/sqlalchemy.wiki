from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.orm import ScopedSession

metadata = MetaData()
metadata.bind = 'sqlite:///'

# a scoped session breaks something
Session = scoped_session(sessionmaker())
mapper = Session.mapper

# this works
#Session = sessionmaker()

a_table = Table('a', metadata,
    Column('id', Integer, primary_key=True),
    Column('data1', String(20))
)
b_table = Table('b', metadata,
    Column('id', Integer, primary_key=True),
    Column('data1', String(20)),
    Column('data2', String(20)),
    Column('some_e_id', Integer, ForeignKey('e.id'))
)
c_table = Table('c', metadata,
    Column('id', Integer, primary_key=True),
    Column('data1', String(20)),
    Column('data2', String(20)),
    Column('data3', String(20)),
    Column('some_e_id', Integer, ForeignKey('e.id'))
)
d_table = Table('d', metadata,
    Column('id', Integer, primary_key=True),
    Column('data1', String(20)),
    Column('data4', String(20))
)
e_table = Table('e', metadata,
    Column('id', Integer, primary_key=True),
    Column('data1', String(20))
)

metadata.create_all()
#    metadata.bind.echo = True

class A(object):
    def __init__(self, **kwargs):
        for k, v in kwargs.iteritems():
            setattr(self, k, v)

class B(A):
    pass

class C(B):
    pass

class D(A):
    pass

class E(A):
    pass

pjoin_all = polymorphic_union({
    'a': a_table,
    'b': b_table,
    'c': c_table,
    'd': d_table,
    'e': e_table
}, 'type', 'pjoin')

pjoin_bc = polymorphic_union({
    'b': b_table,
    'c': c_table
}, 'type', 'pjoin_bc')


a_m = mapper(A, a_table,
             with_polymorphic=('*', pjoin_all),
             polymorphic_on=pjoin_all.c.type,
             polymorphic_identity='a')
b_m = mapper(B, b_table,
             inherits=a_m, concrete=True,
             with_polymorphic=('*', pjoin_bc),
             polymorphic_on=pjoin_bc.c.type,
             polymorphic_identity='b')
c_m = mapper(C, c_table,
             inherits=b_m, concrete=True,
             polymorphic_identity='c')
d_m = mapper(D, d_table,
             inherits=a_m, concrete=True,
             polymorphic_identity='d')
e_m = mapper(E, e_table,
             inherits=a_m, concrete=True,
             polymorphic_identity='e', properties={
    'many_b': relation(B, backref='some_e')
})

session = Session()

e1 = E(data1='e1')
a1 = A(data1='a1')
b1 = B(data1='b1', data2='b1', some_e=e1)
# fails for some reason
c1 = C(data1='c1', data2='c1', data3='c1', some_e=e1)
d1 = D(data1='d1', data4='d1')
e2 = E(data1='e2', many_b=[B(data1='b2', data2='b2'),
                           C(data1='c2', data2='c2', data3='c2')])

session.add(a1)
session.add(b1)
session.add(c1)
session.add(d1)
session.commit()

metadata.bind.echo = True

session.query(A).all()
print "*" * 20, "B", "*" * 20
session.query(B).all()

