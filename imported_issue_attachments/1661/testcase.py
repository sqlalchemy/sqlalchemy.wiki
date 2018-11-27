from sqlalchemy import *

meta = MetaData()
foo = Table(
	'foo', meta,
	Column('x', Boolean),
	)

print case([
	(not_(foo.c.x), 42),
	])
	
