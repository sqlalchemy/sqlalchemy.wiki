from sqlalchemy import create_engine
from sqlalchemy import Table, Column, Integer, String, MetaData, ForeignKey
from sqlalchemy.orm import relation, mapper, sessionmaker, scoped_session
from sqlalchemy.ext.declarative import declarative_base

engine = create_engine('sqlite:///:memory:')

sm = sessionmaker(autoflush=True, autocommit=True, bind=engine)
Session = scoped_session(sm)

Base = declarative_base(bind=engine)

class Parent(Base):
    __tablename__ = 'parent'
    id = Column('id', Integer, primary_key=True)

    def __init__(self, id):
        self.id = id

class Child(Base):
    __tablename__ = 'child'
    id = Column('id', Integer, primary_key=True)
    parent_id = Column('parent_id', Integer, ForeignKey('parent.id'))

    def __init__(self, id, parent):
        self.id = id
        self.parent = parent

Child.parent = relation(Parent, backref='children',
primaryjoin=Child.parent_id==Parent.id)

Base.metadata.create_all(engine)

p1 = Parent(1)
p2 = Parent(2)
p3 = Parent(3)
Session.add_all([p1, p2, p3])

c1 = Child(1, p1)
c2 = Child(2, p1)
c3 = Child(3, p2)
c4 = Child(4, p3)
Session.add_all([c1, c2, c3, c4])

q1 = Session.query(Child)

# PASSED: result1 is a list of 2 children
result1 = q1.filter(Child.parent == p1).all()

# FAILED: result2 is a list of 4 children
result2 = q1.filter(Parent.id == 1).all()

# FAILED: 'InstrumentedAttribute' object has no attribute 'id'
result3 = q1.filter(Child.parent.id == 1).all()