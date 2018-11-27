#!/usr/bin/env python
import os
import sqlalchemy

schema_name = 'test.sql'
sqlite_name = 'test.sq3'

try:
    os.remove(schema_name)
except:
    pass

try:
    os.remove(sqlite_name)
except:
    pass

schema = '''
CREATE TABLE a (id INTEGER PRIMARY KEY);
CREATE TABLE b (id INTEGER PRIMARY KEY REFERENCES a);
'''

sf = open(schema_name, 'w')
sf.write(schema)
sf.close()
os.system('sqlite3 -batch -init ' + schema_name + ' ' + sqlite_name + ' .quit')

engine = sqlalchemy.create_engine('sqlite:///' + sqlite_name)
meta = sqlalchemy.MetaData()
meta.reflect(bind = engine)
