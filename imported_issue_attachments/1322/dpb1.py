from sqlalchemy import *
from sqlalchemy.orm import *

metadata = MetaData('sqlite://')

class Left(object): pass
class Right(object): pass
class Association(object): pass

left_table = Table('left', metadata, Column('id', Integer, primary_key=True))
right_table = Table('right', metadata, Column('id', Integer, primary_key=True))

association_table = Table('association', metadata,
    Column('left_id', Integer, ForeignKey('left.id'), primary_key=True),
    Column('right_id', Integer, ForeignKey('right.id'), primary_key=True))
metadata.create_all()

mapper(Left, left_table)
mapper(Right, right_table)
mapper(Association, association_table, properties={
    'right': relation(Right, backref='assocs'),
    'left': relation(Left, backref='assocs')
})

sess = create_session(autoflush=True)

l, r = Left(), Right()
sess.add_all([l, r])
sess.flush()

a = Association()
a.right = r

l.assocs.append(a)
assert False

sess.flush()
