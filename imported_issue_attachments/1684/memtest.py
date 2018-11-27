import gc

import sqlalchemy;
from sqlalchemy import create_engine 

GC_DEBUG = 0
#GC_DEBUG = 1 #turn on output gc stats  

flags = gc.DEBUG_LEAK
if GC_DEBUG != 0:
	flags |=  gc.DEBUG_STATS

gc.set_debug(flags)

#engine = create_engine('mysql://sqltest:password@127.0.0.1/sql_test?charset=utf8&amp;use_unicode=0')
engine = create_engine('sqlite:///memory')
metadata = sqlalchemy.MetaData()
table = sqlalchemy.Table('sql_test', metadata, sqlalchemy.Column('id', sqlalchemy.Integer), sqlalchemy.Column('name', sqlalchemy.String(50)))
metadata.create_all(engine)
gc.collect(2)
ins = table.insert()
conn = None
try:
	conn = engine.connect()
	print '>>>>> 1st insert'
	res = conn.execute(ins, id = 1, name = '2' )
	gc.collect(2)
	bnds = [o for o in gc.garbage[:] if isinstance(o, sqlalchemy.sql.expression._BindParamClause)]
	if len(bnds) >0:
		print '>>>>> 1st insert', bnds
	print '>>>>> 2nd insert'
	res = conn.execute(ins, id = 3, name = '3' )
	gc.collect(2)
	bnds = [o for o in gc.garbage[:] if isinstance(o, sqlalchemy.sql.expression._BindParamClause)]
	if len(bnds) >0:
		print '>>>>> 2nd insert', bnds
	print '>>>>> 3rd insert'
	res = conn.execute(ins, id = 4, name = '4')
	gc.collect(2)
	bnds = [o for o in gc.garbage[:] if isinstance(o, sqlalchemy.sql.expression._BindParamClause)]
	if len(bnds) >0:
		print '>>>>> 3rd insert',  bnds
finally:
	if conn is not None:
		conn.close()

