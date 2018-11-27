from sqlalchemy import Table, Column, MetaData, Integer, ForeignKey, create_engine
from sqlalchemy.orm import mapper, relation, scoped_session, sessionmaker, backref
meta = MetaData()

table_A = Table('a', meta
    , Column('id', Integer, primary_key=True)
    , Column('data', Integer, default=3)
)

table_B = Table('b', meta
    , Column('id', Integer, primary_key = True)
    , Column('a_id', Integer, ForeignKey('a.id'), nullable = False)
)

table_C = Table('c', meta
    , Column('id', Integer, primary_key = True)
    , Column('a_id', Integer, ForeignKey('a.id'), nullable = False)
)
class A(object):
    pass

class B(object):
    def __init__(self, a):
        self.a = a

class C(object):
    def __init__(self, a):
        self.a = a

mapper(A, table_A)
mapper(B, table_B, properties = {
    'a' : relation(A, uselist=False, single_parent=True, backref=backref('b', uselist=False), cascade="all,delete,delete-orphan")
})
mapper(C, table_C, properties = {
    'a' : relation(A, uselist=False, single_parent=True, backref=backref('c', uselist=False), cascade="all,delete,delete-orphan")
})
    
#engine = create_engine('postgresql+psycopg2://jtate@localhost/insert_test', echo = True)
engine = create_engine('sqlite:///', echo = True)
Session = scoped_session(sessionmaker())
Session.configure(bind = engine)
meta.bind = engine
meta.drop_all()
meta.create_all()

Session.add(C(A()))
Session.add(B(A()))
Session.commit()

#This works
b = Session.query(B).get(1)

a = A()
b.a = a
Session.commit()

#This fails
c = Session.query(C).get(1)

a = A()
a.c = c
Session.add(a)
Session.commit()

