#! /usr/bin/env python
#
# This program demonstrates that, in a MSSQL database, String()
# is realized as a VARCHAR(MAX), as per issue #3039.
#
# On reflecting a table with VARCHAR(MAX), a type is returned
# that does not compile (in SQLAlchemy) because _render_string_type()
# assumes an integer -- not "max".
#
# This program prints out the SQL Alchemy types involved in a sample
# table, then reflects that table to get the realized column types,
# and shows a backtrace as well.
#
#
# Insofar as demonstration programs for bugs need a license, 
# this program is licensed under a Creative Commons CC-0 license.
#
# Author: Adriaan de Groot (adriaan@bionicmutton.org)
#
from sqlalchemy import Integer, String, Text
from sqlalchemy import Column, Table
from sqlalchemy import MetaData
from sqlalchemy import create_engine
from sqlalchemy.engine.reflection import Inspector

engine = create_engine('mssql+pyodbc://user:pass@dsn', echo=True)
metadata = MetaData()

user = Table("sample_table", metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String(80)),
    Column("story", String())
)

metadata.create_all(engine)

print "*** TYPES IN SQLALCHEMY"
for c in user.columns.values():
    print c.name, c.type
print "\n"


print "*** TYPES FROM INSPECTOR"
insp = Inspector.from_engine(engine)
assert "sample_table" in insp.get_table_names()

insp_user = insp.get_columns("sample_table")
for c in insp_user:
    try:
        print c["name"], c["type"]
    except TypeError, e:
        print c["name"], "UNKNOWN TYPE"
        print "   ", type(c["type"]), c["type"].length
        print "   ", e
print "\n"

print "*** BACKTRACE"
for c in insp_user:
    print c["name"], c["type"]

