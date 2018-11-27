from sqlalchemy import *
from sqlalchemy.orm import *

metadata = MetaData('sqlite:///')

class Base(object):
    def __init__(self, **kw):
        for k, v in kw.iteritems():
            setattr(self, k, v)

class A(Base):
    pass

class B(Base):
    pass


a_table = Table('a', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String),
    Column('parent_id', Integer, ForeignKey('a.id'))
#    Column('b_id', Integer, ForeignKey('b.id'))
)

#b_table = Table('b', metadata,
#    Column('id', Integer, primary_key=True),
#    Column('name', String)
#)


#mapper(B, b_table)
mapper(A, a_table, properties={
    'parent': relation(A, remote_side=[a_table.c.id])#,
#    'b': relation(B)
})

Session = sessionmaker()
session = Session()

metadata.create_all()
metadata.bind.echo = True


#b1 = B(name="b1")
a1 = A(name="a1")
a2 = A(name="a2", parent=a1)#, b=b1)

session.add_all([a1, a2]) #, b1])
session.commit()
session.clear()

metadata.bind.echo = True
a = session.query(A).filter_by(name="a2").first()

print "------ after load -------"
# triggers a load of a1... duh!
a.parent = None


