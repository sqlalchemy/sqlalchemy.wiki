from sqlalchemy import *

postgres_engine = create_engine('postgres', {}, 
                                 echo=False )

engine = postgres_engine

testtable = Table("test_table", engine,
    Column("id", Integer,  primary_key=True),
    Column("test_column", Integer, nullable=False),
         )

    
class Tab(object):
    pass
    
testtable.create()

Tab.mapper = mapper(Tab, testtable)

a=Tab()
b=Tab()

a.id = 90
a.test_column = 5

b.id = 100
b.test_column = 8

del b
try:
    print b
except NameError:
    print "b has been removed"

objectstore.commit()

print Tab.mapper.get(100)
