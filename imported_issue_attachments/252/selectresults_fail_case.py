"""Delete fails after access to a lazy attribute.

"""
import sys
from sqlalchemy import *
from sqlalchemy.ext.selectresults import SelectResults

print "This will not fail on sqlite."
print "It will fail on postgres."
print "Assumes a database named test on postgres."

go = raw_input("Press 'c' to continue.  Else, will exit.  ")

if go != 'c':
    sys.exit()

metadata = DynamicMetaData(name="test")

t1 = Table('t1', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String) 
    )

t2 = Table('t2', metadata,
    Column('id', Integer, primary_key=True),
    Column('t1_id', Integer, ForeignKey(t1.c.id)),
    Column('name', String) 
    )

t3 = select([t1.c.id.label('t1_id'), t1.c.name.label('t1_name'),
    t2.c.id.label('t2_id'), t2.c.id.label('t2_name'),
    ],
    t1.c.id == t2.c.t1_id
).alias('t3')

class T1(object):
    pass

class T2(object):
    pass

class T3(object):
    pass

mapper(T1, t1,
)
mapper(T2, t2,
    properties={'t1':relation(T1, backref=backref('t2s', private=True))}
)
mapper(T3, t3)

##engine = create_engine("sqlite:///:memory:")
engine = create_engine("postgres:///test")
engine.echo = True
metadata.connect(engine)
metadata.create_all()

# Populate tables.
session = create_session(bind_to=engine)
for i in range(10):
    t1obj = T1()
    t1obj.name = 'test'
    session.save(t1obj)
    for i in range(5):
        t2obj = T2()
        t2obj.name = 'test'
        t1obj.t2s.append(t2obj)
session.flush()
session.close()

# SelectResults
session = create_session(bind_to=engine)
query = session.query(T3)
sr = SelectResults(query)
ordering = [asc(T3.c.t1_id), desc(T3.c.t2_id), asc(T3.c.t1_name)]
sr = sr.order_by(ordering)
print sr.max(T3.c.t1_id)
session.flush()
session.close()
