# Test for sqlalchemy ticket #1420 - When using convert_unicode=True, regular select returns unicode, select distinct doesn't.
#
# Fist, create database test:
# CREATE DATABASE test OWNER ryan ENCODING 'utf8';

import sqlalchemy as sql
from sqlalchemy import create_engine, MetaData, Table, Column, Unicode

# Put your own connect string:
connect_str = 'postgres://ryan:ryan@localhost/test'

e = create_engine(connect_str, encoding='utf8',
                  convert_unicode=True, assert_unicode=True)
m = MetaData(e)

t = Table('test', m, Column('text', Unicode))

m.create_all()

# insert data
t.delete().execute()
t.insert().values(text=u'abc').execute()
t.insert().values(text=u'def').execute()

# Normal select returns unicode
result = sql.select([t.c.text]).execute().fetchall()
print result
assert isinstance(result[0][0], unicode)

# Select distinct does not return unicode
result = sql.select([t.c.text.distinct()]).execute().fetchall()
print result
assert isinstance(result[0][0], unicode)
