# -*- coding: utf-8 -*-

from sqlalchemy import *
from sqlalchemy.orm import *

engine = create_engine('sqlite://', echo=True)
metadata = MetaData(engine)

tbl_objs = Table('objs', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String(255)),
)
tbl_objs.create()
tbl_objs.insert().execute(
    dict(id=1, name='foo'),
    dict(id=2, name='bar'),
)


query = select(
    [
        tbl_objs.c.id,
        tbl_objs.c.name,
    ]
)
# id=1 is ignored, no auto magic bindparam('id')
# this used to work in 0.3.xx
print query.execute(id=1).fetchall()
# SELECT objs.id, objs.name
# FROM objs
# []
#
# [(1, u'foo'), (2, u'bar')]

query = select(
    [
        tbl_objs.c.id,
        tbl_objs.c.name,
    ],
    tbl_objs.c.id==bindparam('id')
)
# everything is ok
print query.execute(id=1).fetchall()
# SELECT objs.id, objs.name
# FROM objs
# WHERE objs.id = ?
# [1]
#
# [(1, u'foo')]


# no 'id' passed but bindparam is still there, is this correct?
print query.execute().fetchall()
# SELECT objs.id, objs.name
# FROM objs
# WHERE objs.id = ?
# [None]
#
# []
