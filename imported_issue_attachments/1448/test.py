from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import Column, Integer, ForeignKeyConstraint, orm

from sqlalchemy.ext.declarative import declarative_base
DeclarativeBase = declarative_base()

class TreeNode(DeclarativeBase):
    __tablename__ = 'tree_node'

    tree_id = Column(Integer(), primary_key=True)
    node_id = Column(Integer(), primary_key=True)
    parent_node_id = Column(Integer())

    __table_args__ = (
        ForeignKeyConstraint(['tree_id', 'parent_node_id'],
                             ['tree_node.tree_id', 'tree_node.node_id']),
        {}
    )

    parent = orm.relation("TreeNode", remote_side=[tree_id, node_id])

sqlite_engine = create_engine('sqlite://')
DeclarativeBase.metadata.bind = sqlite_engine
session = sessionmaker(bind=sqlite_engine)()

DeclarativeBase.metadata.create_all()

t1 = TreeNode(tree_id=1, node_id=1)
t2 = TreeNode(tree_id=1, node_id=2, parent_node_id=1)

session.add(t1)
session.add(t2)
session.commit()

assert t1.parent == None
assert t2.parent == t1
