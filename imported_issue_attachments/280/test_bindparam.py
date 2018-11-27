from sqlalchemy import *
db = create_engine('sqlite://')
metadata = BoundMetaData(db)

objs = Table('objs', metadata,
    Column('id1', Integer, primary_key = True),
    Column('id2', Integer, primary_key = True),
    Column('name', String(80))
)

metadata.create_all()

objs.insert().execute(
    dict(id1 = 1, id2 = 2, name = '1_2'),
    dict(id1 = 1, id2 = 3, name = '1_3'),
    dict(id1 = 2, id2 = 1, name = '2_1'),
)

metadata.engine.echo = True
u = bindparam('uid')
s = objs.select(or_(objs.c.id1 == u, objs.c.id2 == u))

# change from defalt 'qmark' to 'named'
db.dialect.paramstyle = 'named'
r = s.execute(uid=1).fetchall()
print len(r)

# change back to 'qmark'
db.dialect.paramstyle = 'qmark'
r = s.execute(uid=1).fetchall()
print len(r)


