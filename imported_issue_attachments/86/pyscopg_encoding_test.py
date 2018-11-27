import sys
import sqlalchemy as DB

engine = DB.create_engine('postgres', {'database':'test_be_1', 'host':'localhost', 'user':'postgres', 'password':'abc'})

conn = engine.connection()

class Types(object):
	pass

types_table = DB.Table('types', engine, autoload=True, schema='equipment')
Types.mapper = DB.mapper(Types, types_table)
type = Types.mapper.get(1)

type.long = u'Fins2'

DB.objectstore.get_session().commit()

