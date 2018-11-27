from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.orm.interfaces import MapperExtension

meta = ThreadLocalMetaData()
Session = sessionmaker(autoflush=False, transactional=True)
engine = create_engine("sqlite:///:memory:", echo=False)
session = Session(bind=engine)
meta.bind=engine

class ThreadLocalSession(MapperExtension):
    def get_session(self):
        return session

class Child(object):
    pass

class Parent(object):
    def __init__(self, copy=None):
        self.id = copy.id if copy else None
        self.name = copy.name if copy else None
        if copy:
            self.children.extend(copy.children)
    
    def clone(self):
        parent = Parent(self)
        parent.id = None
        self.current = False
        return parent

child_table = Table(
    "children", meta,
    Column("id", Integer, Sequence("children_id_seq"), primary_key="True"),
    Column("name", String(255), nullable=False),
    Column("current", BOOLEAN, PassiveDefault("1"), nullable=False))

mapper(Child, child_table, extension=ThreadLocalSession())

parent_table = Table(
    "parents", meta,
    Column("id", Integer, Sequence("parents_id_seq"), primary_key="True"),
    Column("name", String(255), nullable=False),
    Column("current", BOOLEAN, PassiveDefault("1"), nullable=False))

parent_child_table = Table(
    "parent_children", meta,
    Column("parent_id", Integer, ForeignKey("parents.id"), nullable=False),
    Column("child_id", Integer, ForeignKey("children.id"), nullable=False))

mapper(Parent, parent_table,
       properties=dict(
          children=relation(Child, secondary=parent_child_table,
                            lazy=True, backref="parents")))

def createDB():
    child_table.create()
    parent_table.create()
    parent_child_table.create()
    
    children = []
    for name in ["child1", "child2", "child3"]:
        child = Child()
        child.name = name
        children.append(child)
        session.save(child)

    session.flush()

    for name in ["parent1", "parent2", "parent3"]:
        parent = Parent()
        parent.name = name
        if name == "parent1":
            parent.children = [children[0], children[1]]
        elif name == "parent2":
            parent.children = [children[0], children[2]]
        else:
            parent.children = [children[1], children[2]]

        session.save(parent)

    session.flush()
    session.commit()

def test():
    child_query = session.query(Child)
    parent_query = session.query(Parent)
    child1 = child_query.get(1)
    assert child1.current
    child1_parents = child1.parents
    assert len(child1_parents) == 2
    child1.current = False
    new_parents = []
    for parent in child1_parents:
        new_parent = parent.clone()
        new_parents.append(new_parent)
        session.save(new_parent)
        new_parent.children = [x for x in parent.children if x.id != 1]

    session.flush()
    session.commit()
    session.clear()
    assert parent_query.count() == 5
    parent1 = parent_query.get(1)
    assert not parent1.current
    assert len(parent1.children) == 2
    parent2 = parent_query.get(2)
    assert not parent2.current
    assert len(parent2.children) == 2
    parent3 = parent_query.get(3)
    assert parent3.current
    assert len(parent3.children) == 2
    parent4 = parent_query.get(4)
    assert parent4.current
    assert len(parent4.children) == 1
    parent5 = parent_query.get(5)
    assert parent5.current
    assert len(parent5.children) == 1
    child1 = child_query.get(1)
    assert len(child1.parents) == 2
    for parent in child1.parents:
        assert parent.id in (1, 2)
        
    child2 = child_query.get(2)
    assert len(child2.parents) == 3
    for parent in child2.parents:
        assert parent.id in (1, 3, 4, 5)

    child3 = child_query.get(3)
    assert len(child3.parents) == 3
    for parent in child3.parents:
        assert parent.id in (2, 3, 4, 5)

if __name__ == "__main__":
    createDB()
    test()
