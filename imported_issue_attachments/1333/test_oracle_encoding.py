# coding: utf-8

import os

assert os.environ['NLS_LANG'] == 'AMERICAN_AMERICA.UTF8'

from sqlalchemy import *

import sqlalchemy
assert tuple(sqlalchemy.__version__.split('.')) >= (0, 5, 2)

import cx_Oracle
assert cx_Oracle.version == '5.0.1'

engine = create_engine('oracle://scott:tiger@127.0.0.1', echo='debug')

from sqlalchemy.databases.oracle import OracleNVarchar

# create a table with an explicit NVARCHAR type as well as 
# a VARCHAR with utf-8 conversion

metadata = MetaData(engine)
t = Table('test_table',
     metadata,
     Column('thedata', OracleNVarchar(50)),
     Column('moredata', Unicode(50))
)

# data with multibyte characters
data = u'm’a réveillé.'
metadata.drop_all()
metadata.create_all()

# insert via SQLAlchemy
t.insert().execute(thedata=data, moredata=data)

dsn = cx_Oracle.makedsn('127.0.0.1', 1521, '')         
conn = cx_Oracle.connect(user='scott', password='tiger', dsn=dsn) 
cursor = conn.cursor()

# insert via cx_oracle.  send the NVARCHAR as Python unicode, for the VARCHAR col, we encode to utf-8.
cursor.execute("insert into test_table (thedata, moredata) values (:thedata, :moredata)", {'thedata':data, 'moredata':data.encode('utf-8')})

# insert via cx_oracle, this time send the NVARCHAR as encoded utf-8, illustrating 
# that cx_oracle can handle either.
cursor.execute("insert into test_table (thedata, moredata) values (:thedata, :moredata)", {'thedata':data.encode('utf-8'), 'moredata':data.encode('utf-8')})

conn.commit()

# select via cx_oracle.  for the VARCHAR col, we decode from utf-8.
# verify that all data is equal to each other and the original test data.
cursor.execute("select thedata, moredata from test_table")
rows = cursor.fetchall()
assert len(rows) == 3
for row in rows:
    assert row[0] == row[1].decode('utf-8') == data

# select via SQLAlchemy
rows = t.select().execute().fetchall()
assert len(rows) == 3
for row in rows:
    assert row[0] == row[1] == data

