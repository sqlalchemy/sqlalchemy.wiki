from sqlalchemy import Column, MetaData, Table, String
from sqlalchemy.schema import CreateTable

m = MetaData()
t = Table('test', m)
c = Column('', String(length=32))
t.append_column(c)

print CreateTable(t)
