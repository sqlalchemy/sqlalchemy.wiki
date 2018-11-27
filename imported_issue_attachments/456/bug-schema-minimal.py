#!/usr/bin/python
from sqlalchemy import *

db = create_engine("mssql://pythonweb:XXXXXXX/giitr")
__metadata__ = BoundMetaData(db)

t = Table('test', __metadata__, Column('id', Integer, primary_key=True), schema='tsr')
class T(object):
    pass
m=mapper(T, t)
#t.create()

session = create_session(bind_to=db)
q=session.query(m)
print q.get(1)
