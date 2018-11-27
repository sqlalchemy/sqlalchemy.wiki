from sqlalchemy import *
from sqlalchemy.orm import *

uri = 'sqlite:///:memory:'
engine = engine = create_engine(uri, echo=True)
metadata = MetaData(bind=engine)


ta = Table('A', metadata,
        Column('ID', Integer, primary_key=True, key='aid_key'),
        Column('A', Integer, key='my_a'),
    )

tb = Table('B', metadata,
        Column('ID', Integer, primary_key=True, key='bid_key'),
        Column('B', Integer, key='my_b'),
    )
tr = Table('R', metadata,
        Column('Afk', Integer, ForeignKey('A.aid_key'), key='one_a'),
        Column('Bfk', Integer, ForeignKey('B.bid_key'), key='one_b'),
        PrimaryKeyConstraint('one_a','one_b')
    )


metadata.drop_all(engine, checkfirst=True)
metadata.create_all(engine, checkfirst=True)


class A(object):
    def __init__(self, a=1):
        self.a = a

class B(object):
    def __init__(self, b=2):
        self.b = b

mapper(A, ta, properties={
    'a': ta.c.my_a,
    'blist': relationship(B, secondary=tr, backref='alist', order_by=tb.c.my_b)
})
mapper(B, tb, properties={
    'b': tb.c.my_b,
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
b2.a = [a1]
session.commit()

## we can use the 'mult' relation to set some values
#a2.bs = [b1,b3]
#session.commit()

session.close()

# get all the objects
print session.query(A).options(eagerload_all('blist')).all()
