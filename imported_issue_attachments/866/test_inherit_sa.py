from sqlalchemy import *
from sqlalchemy.orm import *

metadata = MetaData("sqlite:///")
metadata.bind.echo = True

# ----------------------**--------
# first case - without inheritance
# --------------------------------

a_table = Table('a', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', Unicode(30)),
    Column('other', Unicode)
)
a_table.create()


class A(object): 
    other = {}


a_mapper = mapper(A, a_table)

session = create_session()

a1 = A() 
a1.name = 'a1'
#a1.other = 'test' # no value for other <-- gets inserted as None
session.save(a1)
session.flush()

# ------------------------------
# second case - with inheritance
# ------------------------------

b_table = Table('b', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', Unicode(30)),
    Column('other', Unicode)
)

b_table.create()


class B(object):
    pass

class C(B): 
    other = {}


b_mapper = mapper(B, b_table)
c_mapper = mapper(C, b_table, inherits=b_mapper)

session = create_session()

c1 = C() 
c1.name = 'c1'
#c1.other = 'test' # no value for other <-- tries to insert it as {} (which fails obviously)
session.save(c1)
session.flush()


