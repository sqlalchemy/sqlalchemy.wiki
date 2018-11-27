#!python
import sqlalchemy as sa
import sys

print('Python:', sys.version)
print('SQLAlchemy:', sa.__version__)

engine = sa.create_engine('postgres:///nullbytes')
for row in engine.execute('select version()'):
    print('Postgres:', *row)

metadata = sa.MetaData()
table = sa.Table('user', metadata,
    sa.Column('email_address', sa.String(60)))
metadata.create_all(engine)

engine.execute(table.delete())
engine.execute(table.insert().values(['ben.s.kuhn@gmail.com']))
value = 'ben.s.kuhn@gmail.com\x00 huh??'
for row in engine.execute(table.select().where(
        table.c.email_address == value)):
    print(repr(row[0]), '==', repr(value))

