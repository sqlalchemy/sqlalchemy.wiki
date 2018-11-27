from sqlalchemy import *

# First create the tables (it would be better to use an external db)
engine = create_engine('postgres://localhost/test')
#engine = create_engine('sqlite:///')

meta = BoundMetaData(engine)

table = Table('test', meta,
    Column('id', Integer, primary_key=True),
    Column('test_id', Integer, ForeignKey('test.id')))

meta.create_all()

meta2 = BoundMetaData(engine)

table2 = Table('test', meta2, autoload=True)

meta2.drop_all()
meta2.create_all()   # this fails.

