from sqlalchemy import *
from sqlalchemy.orm import mapper, relation, create_session

engine = create_engine('sqlite:///')
metadata = MetaData()
metadata.bind = engine

parent_table = Table('parent', metadata,
        Column('id', Integer, primary_key=True),
        Column('child_id', Integer, ForeignKey('child.id')),
        )
        
child_table = Table('child', metadata,
        Column('id', Integer, primary_key=True),
        )

metadata.create_all()

class Parent(object): pass

class Child(object): pass

mapper(Parent, parent_table,
        properties=dict(
                child=relation(Child, backref='parents'),
                ),
        )

mapper(Child, child_table)

session=create_session(bind=engine)

query = session.query(Child).filter_by().join(['parents'])
print query # syntax is fine
assert str(query) == """SELECT child.id AS child_id \nFROM child JOIN parent ON child.id = parent.child_id ORDER BY child.oid"""

print 

query = query.filter_by(child_id=3)
print query # "WHERE  AND" appears
assert str(query) == """SELECT child.id AS child_id \nFROM child JOIN parent ON child.id = parent.child_id \nWHERE  AND parent.child_id = ? ORDER BY child.oid"""

