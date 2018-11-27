#!python

from sqlalchemy import *
from sqlalchemy.orm import mapper, relation, create_session

engine = create_engine('sqlite:///')
metadata = MetaData()
metadata.bind = engine

parent_table = Table('parent', metadata,
    Column('id', Integer, primary_key=True),
    Column('child', Integer, ForeignKey('child.id')), # fails
    # this works
    #Column('child', Integer, ForeignKey('child.id'), key='child_id'),
    # or these two lines
    #Column('child', Integer, key='child_id'),
    #ForeignKeyConstraint(['child_id'], ['child.id'], name='parent_child_id_fk')
    )
    
child_table = Table('child', metadata,
    Column('id', Integer, primary_key=True),
)

metadata.create_all()

class Parent(object): 
    pass

class Child(object): 
    pass

mapper(Parent, parent_table,
    properties=dict(
        child=relation(Child)
    ),
    allow_column_override=True,
)

mapper(Child, child_table)

parent = Parent()
parent.id = 1
child = Child()
child.id = 1
parent.child = child

session = create_session(bind=engine)
session.save(parent)
session.save(child)
session.flush()

