from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

Base = declarative_base()

class Parent(Base):
    __tablename__ = 'parent'
    id = Column(Integer, primary_key=True)
    children = relationship("Child", back_populates="parent")

class Child(Base):
    __tablename__ = 'child'
    id = Column(Integer, primary_key=True)
    parent_id = Column(Integer, ForeignKey('parent.id'))
    parent = relationship("Parent", back_populates="children")

engine = create_engine("sqlite://")
sm = sessionmaker(bind=engine)
s = sm()

Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

p1 = Parent()
p2 = Parent()
c = Child()
c.parent = p1
s.add(p1)
s.add(p2)
s.add(c)
s.commit()

assert c in p1.children
assert c not in p2.children
assert c.parent_id == p1.id

c.parent_id = p2.id
c.parent = p2

assert c in p2.children
assert not c in p1.children
assert c.parent_id == p2.id
s.close()

print "PASS"
