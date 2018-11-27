# coding=utf-8
from sqlalchemy import Integer, String, Column, ForeignKey, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relation, backref, sessionmaker

Base = declarative_base()


class Person(Base):
    __tablename__ = 'people'
    id = Column(Integer, primary_key=True)
    discriminator = Column('type', String(50))
    __mapper_args__ = {'polymorphic_on': discriminator}


class Manager(Person):
    __tablename__ = 'managers'
    __mapper_args__ = {'polymorphic_identity': 'manager'}
    id = Column(Integer, ForeignKey('people.id'), primary_key=True)


class Engineer(Person):
    __tablename__ = 'engineers'
    __mapper_args__ = {'polymorphic_identity': 'engineer'}
    id = Column(Integer, ForeignKey('people.id'), primary_key=True)
    primary_language = Column(String(50))
    manager_id = Column(Integer, ForeignKey('managers.id'))
    manager = relation(Manager, primaryjoin=(Manager.id == manager_id))


class LastSeen(Base):
    __tablename__ = 'seen'
    id = Column(Integer, ForeignKey('people.id'), primary_key=True)
    timestamp = Column(Integer)
    taggable = relation(Person,
                        primaryjoin=(Person.id == id),
                        backref=backref("last_seen",
                                        uselist=False,
                                        cascade_backrefs=False,
                                        cascade='delete, delete-orphan'))


engine = create_engine("sqlite:///")
Base.metadata.create_all(engine)

Session = sessionmaker(engine)
session = Session()

print session.query(Engineer, Manager).join("manager")
