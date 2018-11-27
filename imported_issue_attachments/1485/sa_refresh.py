import sqlalchemy
print sqlalchemy.__version__
from sqlalchemy import Table, Column, Integer, String, MetaData, ForeignKey
from sqlalchemy.orm import * 
from sqlalchemy import create_engine

engine = create_engine('sqlite:///memory')
metadata = MetaData(engine)

class A(object):
    def __init__(self, name, parent_id, a_data):
        self.name = name
        self.parent_id = parent_id
        self.a_data = a_data
        self.type = 'A'

class B(A):
    def __init__(self, name, parent_id, a_data, b_data):
        A.__init__(self,name,parent_id, a_data)
        self.b_data = b_data
        self.type = 'B'

class C(B):
    def __init__(self, name, parent_id, a_data, b_data, c_data):
        B.__init__(self,name,parent_id, a_data, b_data)
        self.c_data = c_data
        self.type = 'C'

class D(C):
    def __init__(self, name, parent_id, a_data, b_data, c_data, d_data):
        C.__init__(self,name,parent_id, a_data, b_data, c_data)
        self.d_data = d_data
        self.type = 'D'
        
a_table = Table('a', metadata,
   Column('id', Integer, primary_key=True),
   Column('name', String(50)),
   Column('type', String(30), nullable=False),
   Column('a_data',String(30)),
   Column('parent_id', Integer, ForeignKey('a.id'))
)

b_table = Table('b', metadata,
   Column('id', Integer, ForeignKey('a.id'), primary_key=True),
   Column('b_data', String(50)),
)

c_table = Table('c', metadata,
   Column('id', Integer, ForeignKey('b.id'), primary_key=True),
   Column('c_data', String(50)),
)

d_table = Table('d', metadata,
   Column('id', Integer, ForeignKey('c.id'), primary_key=True),
   Column('d_data', String(50)),
)

mapper(A, a_table, polymorphic_on=a_table.c.type, polymorphic_identity='A', 
       properties={'children': relation(A, order_by=a_table.c.name, lazy=False, join_depth=2)})

mapper(B, b_table, inherits=A, polymorphic_identity='B')
mapper(C, c_table, inherits=B, polymorphic_identity='C')
mapper(D, d_table, inherits=C, polymorphic_identity='D')

metadata.create_all(engine) 
session=create_session()

def print_data(node):
    print node.b_data
    print node.children[0].b_data
    print node.children[0].children[0].b_data
    print "-----"
    

a1=A('abc',None,'def')
session.add(a1)
session.flush()
b1=B('g',a1.id,'h','i')
session.add(b1)
session.flush()
c1=C('j',b1.id,'k','l','m')
session.add(c1)
session.flush()
d1=C('n',c1.id,'o','p','q')
session.add(d1)
session.flush()

bid=b1.id

session.expire_all()

node = session.query(A).get(bid)
print_data(node)
session.refresh(node)
print_data(node)
session.expire_all()
print_data(node)