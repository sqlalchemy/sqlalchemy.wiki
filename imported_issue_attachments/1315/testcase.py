from sqlalchemy import *
from sqlalchemy.orm import *


engine = create_engine('sqlite://')
metadata = MetaData()

table_parent = Table("parent", metadata,
    Column("id", Integer, primary_key=True)
)
table_child = Table("child", metadata,
    Column("id", Integer, primary_key=True),
    Column("parent_id", ForeignKey("parent.id"))
)

class Parent(object):
    pass
class Child(object):
    pass

parent_mapper = mapper(Parent, table_parent)
child_mapper = mapper(
    Child,
    table_child,
    properties={'parent': relation(
        Parent,
        backref='children'
    )}
)

metadata.create_all(bind=engine)
session = create_session(engine)

parent = Parent()
session.add(parent)
session.flush()

child = Child()
child.parent = parent

session.flush([child])

assert parent.children == [child], "%r != %r" % (parent.children, [child])

