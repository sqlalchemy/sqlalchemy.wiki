#!/usr/bin/env python

import sqlalchemy
from sqlalchemy import Table, Column, MetaData
from sqlalchemy.schema import *
from sqlalchemy.types import *

from sqlalchemy import create_engine
engine = create_engine("postgresql://postgres@localhost:5432/test",echo=True)

metadata = MetaData()

group = Table('group', metadata,
    Column('name', String (64), nullable=False ),
    PrimaryKeyConstraint('name', name='group__name'),
)

category = Table('category', metadata,
    Column('name', String (64), nullable=False ),
    PrimaryKeyConstraint('name', name='category__name'),
)

metadata.create_all(engine)

metadata = None
metadata = MetaData()

metadata.reflect(engine)
for table in metadata.tables.keys():
    for con in metadata.tables[table].constraints: 
        engine.execute(DropConstraint(con)) 



