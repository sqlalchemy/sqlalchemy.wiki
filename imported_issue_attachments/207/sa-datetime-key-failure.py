import datetime
from sqlalchemy import *

metadata = DynamicMetaData(name="test")

t1 = Table('t1', metadata,
           Column('id', Integer, primary_key=True),

           Column('lastupdated', DateTime,
                  key='last_updated'),
           )

t2 = Table('t2', metadata,
           Column('id', Integer, primary_key=True),

           Column('last_updated', DateTime),
           )

eng = create_engine("sqlite:///test.db")
metadata.connect(eng)
metadata.create_all()

for t in [t2, t1]:
    print "trying with table %s" % t.name
    ins_query = t.insert()
    d = datetime.datetime(2006,6,14,20,57,37)
    ins_query.execute(dict(last_updated=d))

    sel_q = select([t.c.last_updated])
    result = sel_q.execute()
    row = result.fetchone()
    print row
    assert d == row[0], "%r not equal to %r" % (d, row[0])
