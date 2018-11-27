
from sqlalchemy import *
import random

e=create_engine( 'sqlite://' ,echo=True )

m=BoundMetaData (e )


# data table

datas=Table( 'datas',m,
 Column ( 'id', Integer, primary_key=True,nullable=False ),
 Column ( 'a', Integer , nullable=False ) )


datas.create()

# an associated table ( creating the need to nest queries )

foo=Table('foo',m,
 Column ( 'data_id', Integer, ForeignKey('datas.id'),nullable=False,primary_key=True ),
 Column ( 'bar', Integer ) )

foo.create()

class Data(object): pass
class Foo(object):pass

Data.mapper=mapper(Data,datas)
Foo.mapper=mapper(Foo,foo,properties={'data':relation(Data,backref=backref('foo',uselist=False))})

s=create_session()
for x in range(50):
 d=Data()
 d.a=x
 s.save(d)
s.flush()

# other data

stats=Table('stats',m,
 Column ( 'id', Integer, primary_key=True, nullable=False ),
 Column ( 'data_id', Integer, ForeignKey('datas.id'), index=True ),
 Column ( 'somedata', Integer, nullable=False ))
 
stats.create()

class Stat(object): pass

Stat.mapper=mapper(Stat,stats,properties={'data':relation(Data)})


for x in range(100):
  rid=random.randint(1,50)
  somedata=random.randint(1,50)
  stat=Stat()
  stat.data_id=rid
  stat.somedata=somedata
  s.save(stat)
s.flush()



arb_data=select([stats.c.data_id,func.max(stats.c.somedata).label('max')],stats.c.data_id<=25,group_by=[stats.c.data_id]).alias('arb')

print "Selecting arbitrary Data..."
print arb_data.execute().fetchall()


print "now join/order by arb_data"

q=s.query(Data).options(eagerload('foo')).select(
 from_obj=[datas.join(arb_data,arb_data.c.data_id==datas.c.id)],
 order_by=[desc(arb_data.c.max)],limit=20)

print q
