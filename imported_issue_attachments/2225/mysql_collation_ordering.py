#!/usr/bin/env python

import sqlalchemy as sa

e = sa.create_engine('mysql://USER:PASS@HOST/DBNAME?charset=utf8', echo=True)
c = e.connect()
m = sa.MetaData(e)

t = sa.Table('foo',
    m,
    sa.Column('id', sa.Integer),
    mysql_default_charset='utf8',
    mysql_collate='utf8_unicode_ci')

def get_ddl_for_table():
    result_proxy = c.execute("SHOW CREATE TABLE foo -- get_DDL_for_table")
    DDL = iter(result_proxy).next()[1]
    return DDL

m.drop_all()

c.execute("-- Watch this next create statement. 'collate' is set before 'charset', so gets overridden.")
m.create_all()

actual_ddl = get_ddl_for_table()

print
print "Actual DDL:"
print actual_ddl
print
