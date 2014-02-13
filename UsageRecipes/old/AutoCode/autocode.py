from sqlalchemy import *
from sqlalchemy.databases import information_schema
import string

dburl = '' # <--- include database URL here
db = create_engine(dburl)
metadata = BoundMetaData(db)

sql = select([information_schema.tables.c.table_name,
              information_schema.tables.c.table_schema])

print """from sqlalchemy import *
metadata = BoundMetaData('%s')
""" % dburl

for tname,schema in db.execute(sql):
    tbl = Table(tname, metadata, schema=schema, autoload=True);
    code = repr(tbl)
    code = code.replace(',Column(', ',\n    Column(')
    code = code.replace('BoundMetaData()', 'metadata')
    caps = string.capitalize(tname)

    print """%s = %s
class %s (object):
    pass
mapper(%s, %s)
""" % (tname, code, caps, caps, tname)
