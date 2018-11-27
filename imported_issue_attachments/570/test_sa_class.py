from sqlalchemy import *
from sqlalchemy.orm import *

session = create_session()
db = create_engine('postgres://test:test@localhost/testdb')

db.echo = False
metadata = BoundMetaData(db)

# this one fails with key error on the domain column
test_table = Table('test', metadata, autoload = True)

# This one works fine
#test_table = Table('testconv', metadata, autoload = True)

class Test(object):

	def __repr__(self):
		return "%s(%r,%r)" % (
                      self.__class__.__name__
		    , self.MyColumn
         )

mapper (Test, test_table)


