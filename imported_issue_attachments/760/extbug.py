from sqlalchemy import *
from sqlalchemy.orm import *

meta = MetaData()
test_table = Table('test', meta, Column('id', Integer, primary_key=True))

class TestTable(object):
   pass

class MyExt(MapperExtension):
   pass

Session = scoped_session(sessionmaker())
Session.mapper(TestTable, test_table, extension=MyExt())

print TestTable.query
