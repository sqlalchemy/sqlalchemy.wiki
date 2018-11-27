from pyodbc import *
from random import randint

cs = 'Driver={SQL Server};Server=localhost,1165;Database=master'
conn = connect(cs)
cur = conn.cursor()
cur.execute( """CREATE TABLE #Files (
	[name] [text] COLLATE SQL_Latin1_General_CP1_CI_AS NULL ,
	[content_type] [text] COLLATE SQL_Latin1_General_CP1_CI_AS NULL ,
	[payload] [image] NULL ,
	[id] [int] IDENTITY (1, 1) NOT NULL 
) ON [PRIMARY] TEXTIMAGE_ON [PRIMARY]""" )

name = 'name'
content_type = 'type'

lower = 4000
upper = (100*(2**12))

short = 'x'*lower
big = 'x'*randint(lower+1,upper)
ebig = 'x'*(upper+1)

for v in (short, ebig, big ):
	try:
		print "trying to insert binary of length", len( v ),
		v = Binary(v)
		iq = 'insert into #Files (name,content_type,payload) values (?,?,?)'
		cur.execute( iq, name, content_type, v )
		print 'success'
	except:
		print 'failed'