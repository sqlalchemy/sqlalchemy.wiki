from sqlalchemy import *
from sqlalchemy.orm import *

metadata = MetaData(bind=create_engine('sqlite://', echo=True))

nodes = Table('nodes', metadata,
    Column('id', Integer, primary_key=True),
    Column('parent_id', None, ForeignKey('nodes.id')),
)
metadata.create_all()


class Node(object):
    pass        

mapper(Node, nodes, properties={
    'parent': relation(Node, remote_side=[nodes.c.id])
})

session = sessionmaker(autocommit=False)()

a = Node()
a.parent = a
session.add(a)
session.flush() # Inserts parent_id=NULL 


b = Node()
c = Node()
b.parent = c
c.parent = b

session.add(b)
session.add(c)
session.flush() # Fails with a pretty obscure error message
