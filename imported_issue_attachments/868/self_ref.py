
from sqlalchemy import *
from sqlalchemy.orm import *

################
# SETUP
################

engine = create_engine("sqlite:///:memory:")
engine.echo = True

metadata = MetaData(engine)
   
node_table = Table("node", metadata,
    Column("id", Integer, primary_key=True),
    Column("parent_id", Integer, ForeignKey("node.id")),
    Column("bigattr", String))

node_table.create()

node_table.insert().execute([
    {"id": 1, "parent_id": 0, "bigattr": "Node 1"}, 
    {"id": 2, "parent_id": 1, "bigattr": "Node 2: Child of Node 1"},
    {"id": 3, "parent_id": 2, "bigattr": "Node 3: Child of Node 2"}
])

class Node(object):
    pass
    
mapper(Node, node_table, properties={
    "bigattr": deferred(node_table.c.bigattr),
    "children": relation(Node, join_depth=3)
})

session = create_session(engine)

################
# TEST
################

# ok
print session.query(Node).options(eagerload("children")).first()

session.clear()

# death
print session.query(Node).options(undefer("bigattr"), eagerload("children")).first()



