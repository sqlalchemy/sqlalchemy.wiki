import sys
import sqlalchemy as DB

engine = DB.create_engine('postgres', {'database':'test', 'host':'localhost', 'user':'xxx', 'password':'xxx'}, convert_unicode=True)

conn = engine.connection()

class UnicodeTable(object):
	pass

unicode_table = DB.Table('unicode_table', engine,
	DB.Column('id', DB.Integer, DB.Sequence('uni_id_seq', optional=True), primary_key=True),
	DB.Column('data', DB.String(250))
	)
unicode_table.create()

UnicodeTable.mapper = DB.mapper(UnicodeTable, unicode_table)

obj = UnicodeTable()
obj.data = u'x m\xe2\x80\x99a r\xc3\xa9veill\xc3\xa9.'
try:
	DB.objectstore.get_session().commit()
	obj = None
	DB.objectstore.get_session().clear()
	DB.objectstore.get_session().refresh()
	obj = UnicodeTable.mapper.get(1)
	print repr(obj.data)
finally:
	DB.objectstore.get_session().clear()
	unicode_table.drop()
	DB.objectstore.get_session().commit()
