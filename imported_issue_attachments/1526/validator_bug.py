from sqlalchemy import create_engine, Table, Column, Integer, String, MetaData, ForeignKey
from sqlalchemy.orm import mapper, relation, sessionmaker
from sqlalchemy.orm.mapper import validates

DB_URI='postgres://postgres@localhost/postgres' #Replace this accordingly
db_engine=create_engine(DB_URI, echo=False)
metadata = MetaData()

class Node(object):

    def __init__(self, name):
        self.name = name        

    @validates('children')
    def validateChildren(self, key, child):
        if child in self.children:
            raise Exception('Node already a child of this parent!')
        return child

nodes = Table('nodes',
              metadata,
              Column('id', Integer, primary_key=True),
              Column('name', String(100), nullable=False, unique=True))

node_rollup = Table('node_rollup',
                    metadata,
                    Column('node_id', Integer, ForeignKey('nodes.id'), primary_key=True),
                    Column('parent_id', Integer, ForeignKey('nodes.id'), primary_key=True))

mapper(Node, nodes, properties = {
        'parents': relation(Node,
                            secondary=node_rollup,
                            primaryjoin=nodes.c.id==node_rollup.c.node_id,
                            secondaryjoin=node_rollup.c.parent_id==nodes.c.id,
                            backref='children')
        })


if __name__ == '__main__':
    metadata.create_all(db_engine)
    s=sessionmaker(bind=db_engine)()
    try:
        #If we commit at the end, everything works OK
        a_root = Node('A Root')
        a_child1 = Node('A child 1')
        a_child2 = Node('A child 2')
        a_child1.parents.append(a_root)
        a_child2.parents.append(a_root)
        assert a_root.children == [a_child1, a_child2]
        s.add_all([a_root, a_child1, a_child2])
        s.commit()

        #If we commit after each operation, wierd things start happening
        b_root = Node('B Root')
        s.add(b_root)
        s.commit()
        b_child1 = Node('B child 1')
        s.add(b_child1)
        s.commit()
        b_child2 = Node('B child 2')
        s.add(b_child2)
        s.commit()
        b_child1.parents.append(b_root)
        b_child2.parents.append(b_root)
        s.commit()
        assert b_root.children == [b_child1, b_child2] #Fails, will actually be just [b_child2]

    finally:
        s.close()
        metadata.drop_all(db_engine)
