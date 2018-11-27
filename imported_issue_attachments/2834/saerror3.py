from sqlalchemy import *
from sqlalchemy.orm import *

uri = 'sqlite:///:memory:'
engine = engine = create_engine(uri, echo=True)
metadata = MetaData(bind=engine)
q = False


ta = Table('A', metadata,
        Column('ID', Integer, primary_key=True, key='aid_K', quote=q),
        Column('A', Integer, key='my_A', quote=q),
        quote = q
    )

tb = Table('B', metadata,
        Column('ID', Integer, primary_key=True, key='bid_K', quote=q),
        Column('B', Integer, key='my_B', quote=q),
        Column('Afk', Integer, ForeignKey('A.aid_K'), key='one_A', quote=q),
        quote = q
    )
#tr = Table('R', metadata,
#        Column('Afk', Integer, ForeignKey('A.aid_key'), key='one_a', quote=q),
#        Column('Bfk', Integer, ForeignKey('B.bid_key'), key='one_b', quote=q),
#        PrimaryKeyConstraint('one_a','one_b'),
#        quote = q
#    )


metadata.drop_all(engine, checkfirst=True)
metadata.create_all(engine, checkfirst=True)


class A(object):
    def __init__(self, a=1):
        self.a = a

class B(object):
    def __init__(self, b=2, a=None):
        self.b = b
        self.thea = a

mapper(A, ta, properties={
    'a': ta.c.my_A,
})
mapper(B, tb, properties={
    'b': tb.c.my_B,
    'thea': relationship(A, backref='blist')
})


Session = sessionmaker(bind=engine)
session = s = Session()

a1 = A(1) ; session.add(a1)
#a2 = A(2) ; session.add(a2)
#a3 = A(3) ; session.add(a3)
#b1 = B(1) ; session.add(b1)
b2 = B(2) ; session.add(b2)
#b3 = B(3) ; session.add(b3)

# we can use the 'single' relation to set a value
b2.thea = a1
session.commit()

session.close()

# get all the objects
print session.query(B).options(eagerload_all('thea')).all()
