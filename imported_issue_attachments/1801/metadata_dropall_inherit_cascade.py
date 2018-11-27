#!/usr/bin/env python
"""
Test script showing how metadata.drop_all() doesn't quite work with 
PG INHERIT

tested with SA 0.6 on RHEL x64, python 2.4

Author:  Gregg Lind <gregg.lind at gmail.com>
License:  Public Domain
"""

import getpass
import subprocess

me = getpass.getuser()
# assuming you are a user who can create and drop dbs in postgres
subprocess.call('dropdb blah2'.split())
subprocess.call(('createdb blah2 --no-password --owner %s' % (me,)).split())
dburi = 'postgresql://%s:@localhost/blah2' % (me,)

from sqlalchemy import *
engine = create_engine(dburi)
metadata = MetaData(engine)

# table
summary = Table(
    'summary',metadata,
    Column('country',String)
)

metadata.create_all()
summary_inh_stmt = "CREATE TABLE summary_inherited ( CHECK ( country='US' ) ) INHERITS (summary)"
engine.execute(summary_inh_stmt)

metadata.reflect()

metadata.drop_all()

# Gives error!
'''
InternalError: (InternalError) cannot drop table summary because other objects depend on it
DETAIL:  table summary_inherited depends on table summary
HINT:  Use DROP ... CASCADE to drop the dependent objects too.
 '\nDROP TABLE summary' {}

'''

## suggested fixes at:  http://blog.pythonisito.com/2008/01/cascading-drop-table-with-sqlalchemy.html




