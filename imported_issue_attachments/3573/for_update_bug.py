#!/usr/bin/env python3


from sqlalchemy import create_engine, Table, Column, Integer, String, MetaData
from sqlalchemy.sql import select


if __name__ == "__main__":
    engine = create_engine("postgresql://postgres@localhost/postgres", echo=True)
    conn = engine.connect()

    conn.execute("create schema s1")

    metadata = MetaData()
    users = Table('users', metadata,
                  Column('id', Integer, primary_key=True),
                  Column('name', String),
                  schema='s1')

    metadata.create_all(engine)

    conn.execute(users.insert(), [{'name': 'jack'}])

    s = select([users.c.name]).with_for_update(nowait=True, of=users)
    conn.execute(s)
