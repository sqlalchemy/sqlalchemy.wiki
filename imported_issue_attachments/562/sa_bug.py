#!/usr/bin/python

from sqlalchemy import *

table_params = {
    'mysql_engine': 'InnoDB',
    'mysql_default charset': 'utf8',
}

dbURL = 'mysql://user:login@host/db?charset=utf8'

metadata = DynamicMetaData()

TA = Table(
    'A', metadata,
    Column('id', Integer, primary_key=True),
    **table_params
)

TB = Table(
    'B', metadata,
    Column('id', Integer, primary_key=True),
    **table_params
)

TAB = Table(
    'AB', metadata, 
    Column('aID', Integer, ForeignKey('A.id'), nullable=False),
    Column('bID', Integer, ForeignKey('B.id'), nullable=False),
    PrimaryKeyConstraint('aID', 'bID'),
    **table_params
)

class A(object): pass
class B(object): pass

mapper(A, TA,
       properties={'bs': relation(B, secondary=TAB)})
mapper(B, TB)

TS = select([TA, func.count('*').label('cnt')], None,
            [TB.join(TAB).join(TA)], group_by=[TA.c.id]).alias('S')

S = mapper(A, TS, non_primary=True, order_by=[desc('cnt')])


database = create_engine(dbURL)
metadata.create_all(database)

session = create_session(database)

# fill
a = A()
b = B()
a.bs.append(b)
session.save(b)
session.save(a)
session.flush()

# test
as = session.query(S).select()
print getattr(as[0], 'cnt', None) # Doesn't work
session.clear()
as = session.query(S).select()
print getattr(as[0], 'cnt', None) # Works

metadata.drop_all(database)

# vim: set sts=4 sw=4 ai et:
