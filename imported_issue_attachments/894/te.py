#!/usr/bin/env python
from sqlalchemy import *
metadata = MetaData()

main = Table('main', metadata,
    Column('id', Integer, primary_key = True,  autoincrement=False),
    Column('name', Unicode, nullable = False),
)
sub = Table('sub', metadata,
    Column('id', Integer, ForeignKey(main.c.id), primary_key = True,  autoincrement=False),
    Column('name', Unicode, primary_key = True),
    Column('value', Unicode, nullable = False)
)
subquery = select(columns = [sub.c.name],
                  whereclause = and_(sub.c.id==main.c.id,sub.c.value==u'test')).as_scalar()
mainquery = select(columns = [main.c.name, subquery],  whereclause = and_(subquery==u'test3'))
print str(mainquery)
