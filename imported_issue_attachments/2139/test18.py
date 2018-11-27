#! /usr/bin/env python

from sqlalchemy import (create_engine, Column, Integer, MetaData, ForeignKey,
                        Sequence, String)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relation, column_property
from sqlalchemy.sql import select, func

engine = create_engine('sqlite://', echo=True)
Session = sessionmaker(bind=engine)
session = Session()

Base = declarative_base()

class Name(Base):
    __tablename__ = "name"

    id = Column(Integer, Sequence('name_seq'), primary_key=True)
    name = Column(String)

class Entry(Base):
    __tablename__ = "entry"

    id = Column(Integer, Sequence('entry_seq'), primary_key=True)
    name_id = Column(Integer, ForeignKey("name.id"), nullable=False)
    type = Column(String, nullable=False)

    name = relation(Name)

    __mapper_args__ = {"polymorphic_on": type,
                       "polymorphic_identity": "entry"}

class Alias(Entry):
    __tablename__ = "alias"

    entry_id = Column(Integer, ForeignKey('entry.id'), primary_key=True)
    target_id = Column(Integer, ForeignKey('name.id'), nullable=False)

    target = relation(Name, primaryjoin=target_id == Name.id)

    __mapper_args__ = {"polymorphic_identity": "alias"}

Entry.alias_cnt = column_property(
    select([func.count()],
           Entry.name_id == Alias.target_id)
    .label("alias_cnt"))


Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

n1 = Name(name="Entry name")
n2 = Name(name="Alias name")
session.add_all([n1, n2])

session.add(Entry(name=n1))
session.add(Alias(name=n2, target=n1))

session.commit()

# This works...
q = session.query(Entry).join(Name).filter_by(name="Entry name")
assert q.one().alias_cnt == 1

# ... and this does not
q = session.query(Entry).with_polymorphic('*').join(Name).filter_by(name="Entry name")
assert q.one().alias_cnt == 1
