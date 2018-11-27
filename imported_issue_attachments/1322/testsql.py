from sqlalchemy import Column, Integer, String, Table, create_engine
from sqlalchemy import orm, MetaData, Column, ForeignKey
from sqlalchemy.orm import mapper, relation

#engine = create_engine('sqlite:///:memory:', echo=True)
engine = create_engine('postgres://user:password@localhost:5432/database')

metadata = MetaData(bind=engine)

class Left(object): pass
class Right(object): pass
class Association(object): pass


left_table = Table('left', metadata,
    Column('id', Integer, primary_key=True))

right_table = Table('right', metadata,
    Column('id', Integer, primary_key=True))

association_table = Table('association', metadata,
    Column('left_id', Integer, ForeignKey('left.id'), primary_key=True),
    Column('right_id', Integer, ForeignKey('right.id'), primary_key=True),
    Column('data', String(50))
    )

mapper(Left, left_table, properties={
    'rights':relation(Association, backref='left')
})

mapper(Association, association_table, properties={
    'right':relation(Right, backref='lefts')
})

mapper(Right, right_table)


metadata.create_all()

s = orm.sessionmaker(bind=engine)()

r = Right()
s.add(r)
s.flush()
r_id = r.id

l = Left()
s.add(l)
#s.flush() # nosklo says this flush also worked around the bug, but it didn't for me
a = Association()
a.data = 'foo'
r = s.query(Right).filter(Right.id==r_id).one()
#r = s.query(Right).get(r_id) # using this query instead of the above works around the bug
s.add(r)
s.flush()
a.right = r
#s.flush() #explicit flush triggers bug
l.rights.append(a) # Bug triggered here with no modifications

s.add_all([a, l])
s.commit()

