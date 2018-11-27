from sqlalchemy.orm import mapper, relationship, sessionmaker
from sqlalchemy import create_engine, Table, Column, MetaData
from sqlalchemy import ForeignKey, Integer

engine = create_engine("sqlite://", echo=True)
metadata = MetaData(bind=engine)

b = Table("b", metadata,
    Column("id", Integer, primary_key=True))

a = Table("a", metadata,
    Column("id", Integer, primary_key=True),
    Column("b_id", Integer, ForeignKey("b.id")))

metadata.create_all()

class A(object):
    pass

class B(object):
    pass

mapper(B, b)
mapper(A, a, {
    "b": relationship(
        B,
        primaryjoin=a.c.b_id + 2 == b.c.id,
        foreign_keys=[a.c.b_id + 2],
        viewonly=True)
    })

session = sessionmaker(bind=engine)()
session.query(A)
