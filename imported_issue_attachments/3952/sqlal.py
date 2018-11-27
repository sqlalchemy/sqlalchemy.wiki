#! /usr/bin/env python

import sqlalchemy as sa
from sqlalchemy import create_engine
from sqlalchemy.dialects import sqlite
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker


BaseModel = declarative_base()

class Data(BaseModel):
    __tablename__ = 'Data'
    pkey = sa.Column(sa.Integer(), primary_key=True, autoincrement=True)
    created_at = sa.Column(
        sa.DateTime().with_variant(
            sqlite.DATETIME(truncate_microseconds=True), 'sqlite'),
        server_default=sa.func.now())


engine = create_engine('sqlite:///db.sqlite3', echo=True)
BaseModel.metadata.bind = engine
BaseModel.metadata.create_all()

Session = sessionmaker(bind=engine)
session = Session()
row = Data()
session.add(row)
session.commit()

rows = session.query(Data).all()
r = rows[0]

found = session.query(Data).filter(Data.created_at == r.created_at).all()
print(found)
