

from sqlalchemy import *

class MyExt(MapperExtension):
	def populate_instance(self, mapper, selectcontext, row, instance, identitykey, isnew):
		print "Hello World"
		return EXT_PASS


e=create_engine('sqlite://memory')
ts=Table('ts',e,
	Column ( 'id',Integer,primary_key=True),
	Column ( 'dat',Integer,nullable=False))
ts.create()

class T(object): pass
T.mapper=mapper(T,ts)

s=create_session()
for x in range(10):
 t=T()
 t.dat=x
 s.save(t)
s.flush()


print "Executing query with extension.."
somedata=s.query(T).options(extension(MyExt())).select()
print "...should have seen 'Hello World' a few times."
