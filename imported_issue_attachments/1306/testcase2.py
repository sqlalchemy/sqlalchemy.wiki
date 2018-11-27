from sqlalchemy import *
from sqlalchemy.orm import *


engine = create_engine('sqlite://')
metadata = MetaData()

table_base = Table("base", metadata,
    Column("id", Integer, primary_key=True),
    Column("descr", String)
)
table_parent = Table("parent", metadata,
    Column("id", ForeignKey("base.id"), primary_key=True)
)
table_child = Table("child", metadata,
    Column("id", ForeignKey("base.id"), primary_key=True),
    Column("parent_id", ForeignKey("parent.id"))
)

class Base(object):
    pass
class Parent(Base):
    pass
class Child(Base):
    pass

base_mapper = mapper(
    Base,
    table_base,
    polymorphic_on=table_base.columns['descr']
)
parent_mapper = mapper(
    Parent,
    table_parent,
    inherits=Base,
    polymorphic_identity='parent'
)
child_mapper = mapper(
    Child,
    table_child,
    inherits=Base,
    polymorphic_identity='child',
    properties={'parent': relation(
        Parent,
        backref='children',
        primaryjoin=table_child.c.parent_id == table_parent.c.id
    )}
)

# base_mapper's method `polymorphic_iterator` always yields `base_mapper`
# as first item and last two items are `child_mapper` and `parent_mapper`
# in no particular order (they come from `set` type mapper's property
# `_inheriting_mappers`).
# when it yields "base -> parent -> child", issue does not repoduce.
# if order is "base -> child -> parent", issue is reproduceble always.
base_mapper.polymorphic_iterator = lambda: [base_mapper, child_mapper, parent_mapper]

metadata.create_all(bind=engine)
session = sessionmaker(bind=engine)()

parent = Parent()
session.add(parent)

children = [Child(), Child(), Child()]
parent.children = children

# here goes troubles. `UOWTask._sort_circular_dependencies` find two
# tasks instead of one (when `base_mapper.polymorphic_iterator`
# yields "base -> parent -> child" it found one). accidentally state
# with key `<class '__main__.Base'>, (None,)` twice added to session's
# identity map (for second and third children) during flush postprocess
# in `Session._register_newly_persistent`.
session.flush([children[0]])

session.add(children[1]) # <- crash.
# "Can't attach instance <Child at ...>; another instance with key (<class '__main__.Base'>, (None,)) is already present in this session."


