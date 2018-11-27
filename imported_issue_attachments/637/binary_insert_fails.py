from sqlalchemy import *
from random import randint

uri = 'mssql://localhost:1165/master'

metadata = default_metadata
metadata.connect( uri )
#metadata.engine.echo = True

files = Table( '#files', metadata,
	Column( 'name', String ),
	Column( 'payload', Binary ),
	Column( 'content_type', String ),
	Column( 'id', Integer, primary_key=True ),
	)

files.create()

class File( object ):
	pass

mapper( File, files )

lower = 4000
upper = (100*(2**12))

short = 'x'*lower
big = 'x'*randint(lower+1,upper)
ebig = 'x'*(upper+1)

name = 'name'
content_type = 'type'

def tryMapper():
	print 'using mapper method'
	session = create_session()

	for v in (short, ebig, big):
		try:
			print 'Trying binary value of length', len( v ),
			ob = File()
			ob.name = name
			ob.payload = v
			ob.content_type = content_type

			session.save( ob )
			session.flush()
			print 'success'
		except:
			print 'failed'

def tryTable():
	print 'using table method'
	i = files.insert()
	for v in (short, ebig, big):
		try:
			print 'Trying binary value of length', len( v ),
			i.execute( name = name, content_type = content_type, payload = v )
			print 'success'
		except:
			print 'failed'
			raise

tryTable()
tryMapper()
