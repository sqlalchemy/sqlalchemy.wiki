#! /usr/bin/env python

from sqlalchemy import create_engine, Column, Integer, String, MetaData, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relation, subqueryload

engine = create_engine('sqlite://', echo=True)
Session = sessionmaker(bind=engine)
session = Session()

Base = declarative_base()

class Related(Base):
    __tablename__ = "related"
    id = Column(Integer, primary_key=True)


class Foo(Base):
    __tablename__ = "foo"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    related_id = Column(Integer, ForeignKey("related.id"), nullable=False)
    __mapper_args__ = {'polymorphic_on': name}

    related = relation(Related)


class Bar(Foo):
    __tablename__ = "bar"

    foo_id = Column(Integer, ForeignKey("foo.id"), primary_key=True)
    __mapper_args__ = {'polymorphic_identity': 'bar'}


class Baz(Foo):
    __tablename__ = "baz"

    foo_id = Column(Integer, ForeignKey("foo.id"), primary_key=True)
    __mapper_args__ = {'polymorphic_identity': 'baz'}


Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

session.add(Bar(related=Related()))
session.add(Baz(related=Related()))
session.commit()

# Loads the 'related' table multiple times...
session.query(Foo).options(subqueryload("related")).all()
