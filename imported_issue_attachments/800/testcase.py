from sqlalchemy import *

ORA_DB_URL = 'oracle://scott:tiger@localhost'
db = create_engine(ORA_DB_URL, convert_unicode=True, encoding='cp1252')
Table('dual', MetaData(db), schema='sys', autoload=True)
