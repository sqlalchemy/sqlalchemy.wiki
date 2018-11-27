from sqlalchemy import *
from sqlalchemy.sql import *
from sqlalchemy.orm import *

engine = create_engine('sqlite://')

metadata = MetaData(bind=engine)

nodes = Table('nodes', metadata,
    Column('id', Integer, primary_key=True),
    Column('parent_id', Integer, ForeignKey('nodes.id'))
)

fribbits = Table('fribbits', metadata,
                 Column('id', Integer, primary_key=True),
                 Column('node_id', Integer, ForeignKey('nodes.id'))
)

metadata.drop_all()
metadata.create_all()

nodes.insert().execute([
    {'id': 1, 'parent_id': None},
    {'id': 10, 'parent_id': 1},
    {'id': 20, 'parent_id': 1},
    {'id': 100, 'parent_id': 10},
    {'id': 1000, 'parent_id': 100}
])

fribbits.insert().execute([
    {'id': 4444, 'node_id': 1000},
    {'id': 444, 'node_id': 100},
    {'id': 44, 'node_id': 10},
    {'id': 4, 'node_id': 1}
])

class Node(object):
    
    def __repr__(self):
        return 'id: %r, parent_id: %r' % (self.id, self.parent_id)
    
    def list_to_root(self):
        if self.parent_id == None:
            return []
        else:
            result = []
            result.append(self)
            return result + self.parent.list_to_root()
    
class Fribbit(object):
    
    def __repr__(self):
        return 'fribbit id: %r' % (self.id)
    

mapper(Node, nodes, properties={
        'parent': relation(Node, uselist=False, remote_side=[nodes.c.id])
        })

mapper(Fribbit, fribbits, properties={
    'node': relation(Node, uselist=False)
    })

Session = sessionmaker(bind=engine)
session = Session()

f = session.query(Fribbit).get(4444)
print "here's a fribbit... ", f

n = f.node
print "  and its node... ", n

l = n.list_to_root()
print "  -- here's that node's ancestry...", l

print "*working case* here are all Fribbits whose nodes are in that ancestry:",
y = map(lambda item:item.id, l)
t = session.query(Fribbit).filter(Fribbit.node_id.in_(y)).all()
print t

print "**broken case** here are all Fribbits whose nodes are in that ancestry:",
z = session.query(Fribbit).filter(Fribbit.node.in_(l)).all()
print z


