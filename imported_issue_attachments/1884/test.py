#! /usr/bin/python

import sqlalchemy
print sqlalchemy.__version__

from sqlalchemy import create_engine
engine = create_engine('firebird://SYSDBA:masterkey@localhost//bbdd//pyrep.fdb', echo=True)

from sqlalchemy import Table, Column, Integer, String, MetaData, ForeignKey

metadata = MetaData()


group_table = Table('users_groups', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String(60))
)


users_table = Table('users', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String(60)),
    Column('group', Integer, ForeignKey("users_groups.id", ondelete="restrict"))
)


metadata.create_all(engine) 