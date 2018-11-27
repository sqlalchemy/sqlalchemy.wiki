from sqlalchemy import *

metadata = MetaData()

a = Table('a', metadata,
          Column('key1', Integer, primary_key=True),
          Column('key2', String(40), primary_key=True))

b = Table('b', metadata,
          Column('a_key1', None),
          Column('a_key2', None),
          Column('id', Integer, primary_key=True),
          ForeignKeyConstraint(['a_key1', 'a_key2'],
                               ['a.key1', 'a.key2']))

