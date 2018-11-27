
from sqlalchemy import *
from sqlalchemy.orm import *

################
# SETUP
################

engine = create_engine("sqlite:///:memory:")
metadata = MetaData(engine)
    
cat_table = Table("cat", metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String))

cat_table.create()
cat_table.insert().execute(id=1, name="Frisky")

class Cat(object): 
    def __repr__(self):
        return "Cat Object"
    
mapper(Cat, cat_table)

session = create_session(engine)

################
# TEST
################

result = session.query(Cat).add_column(cat_table.c.name).first()

print result

if isinstance(result, tuple) and len(result) == 2:
    print "Using columns directly off the Table object works"
else:
    print "Using columns directly off the Table object doesn't work!"
    
result = session.query(Cat).add_column(Cat.c.name).first()

print result

if isinstance(result, tuple) and len(result) == 2:
    print "Using columns off the instrumented class' .c. works"
else:
    print "Using columns off the instrumented class' .c. doesn't work!"
    
result = session.query(Cat).add_column(Cat.name).first()

print result

if isinstance(result, tuple) and len(result) == 2:
    print "Using attributes directly off the instrumented class works"
else:
    print "Using attributes directly off the instrumented class doesn't work!"

################   
# Expected output on 0.4.0:
################

"""
(Cat Object, u'Frisky')
Using columns directly off the Table object works
(Cat Object, u'Frisky')
Using columns off the instrumented class' .c. works
(Cat Object,)
Using attributes directly off the instrumented class doesn't work!
"""



