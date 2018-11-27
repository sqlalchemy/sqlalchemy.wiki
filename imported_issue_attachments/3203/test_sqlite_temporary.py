#!/usr/bin/env python

import os
from sqlalchemy import *


if os.path.exists('test.sqlite'):
    os.unlink('test.sqlite')


engine = create_engine('sqlite:///test.sqlite')
insp = inspect(engine)
conn = engine.connect()

meta = MetaData()
meta.bind = engine

table = Table('test_reflection', meta,
              Column('a', Integer))
table.create()

table = Table('test_temp_reflection', meta,
              Column('a', Integer),
              prefixes=['TEMPORARY'])
table.create()

print insp.get_unique_constraints('test_reflection')
print insp.get_unique_constraints('test_temp_reflection')
