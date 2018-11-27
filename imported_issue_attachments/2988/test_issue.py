#!/usr/bin/env python
# coding: utf-8

import sqlalchemy as sa


eng = sa.create_engine('sqlite://')
meta = sa.MetaData(bind=eng)

try:
    table_reflected = sa.Table('testtbl', meta, autoload=True)
except sa.exc.NoSuchTableError:
    pass


assert 'testtbl' not in meta.tables
