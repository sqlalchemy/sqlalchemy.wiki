from sqlalchemy import create_engine
from sqlalchemy import Column, ForeignKey, Table
from sqlalchemy.types import Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship


engine_url = 'sqlite://'
engine = create_engine(engine_url)
Base = declarative_base()
Base.metadata.bind = engine

Session = sessionmaker(autoflush=False)

association_table = Table(
    'association',
    Base.metadata,
    Column('left_id', Integer, ForeignKey('left.id')),
    Column('right_id', Integer, ForeignKey('right.id'))
)


class Child(Base):
    __tablename__ = 'right'
    id = Column(Integer, primary_key=True)


class Parent(Base):
    __tablename__ = 'left'
    id = Column(Integer, primary_key=True)

    children = relationship(
        "Child",
        secondary=association_table,
        backref="parents")

Base.metadata.create_all()
session = Session()

# if we use Parent or Child in a query, everything works as expected...
#q = session.query(Parent)

# but if not, asking just for an column entity will raise
# AttributeError: type object 'Child' has no attribute 'parents'
q = session.query(Child.id).join(Child.parents)
