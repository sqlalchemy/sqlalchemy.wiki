

from sqlalchemy import *

metadata = MetaData()

t = Table('t', metadata,
            Column('t_id', Integer, key='id', primary_key=True),
)

t2 = Table('t2', metadata,
           Column('t_id', Integer, ForeignKey('t.id'), key='id', primary_key=True),
           Column('fk', Integer, ForeignKey('t.id'))
)

m2 = MetaData()
t2.tometadata(m2)
