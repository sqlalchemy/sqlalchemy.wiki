#! /usr/bin/env python

from sqlalchemy import (create_engine, Column, Integer, MetaData, ForeignKey,
                        Sequence, String)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relation, backref, subqueryload

engine = create_engine('sqlite://', echo=True)
Session = sessionmaker(bind=engine)
session = Session()

Base = declarative_base()

class Cpu(Base):
    __tablename__ = "cpu"

    id = Column(Integer, Sequence('cpu_seq'), primary_key=True)
    name = Column(String, nullable=False)

class HardwareEntity(Base):
    __tablename__ = "hw_ent"

    id = Column(Integer, Sequence('hw_ent_seq'), primary_key=True)
    hw_type = Column(String, nullable=False)
    name = Column(String, nullable=False)

    __mapper_args__ = {"polymorphic_on": hw_type}

class Machine(HardwareEntity):
    __tablename__ = "machine"

    hw_ent_id = Column(Integer, ForeignKey("hw_ent.id"), primary_key=True)
    cpu_id = Column(Integer, ForeignKey("cpu.id"), nullable=False)

    cpu = relation(Cpu)

    __mapper_args__ = {"polymorphic_identity": "machine"}

class Interface(Base):
    __tablename__ = "interface"

    hw_ent_id = Column(Integer, ForeignKey("hw_ent.id"), primary_key=True)
    hw_ent = relation(HardwareEntity, innerjoin=True,
                      backref=backref('interfaces',
                                      cascade='all, delete-orphan'))

Base.metadata.create_all(engine)

c1 = Cpu(name="intel")
c2 = Cpu(name="amd")
m1 = Machine(name="host1", cpu=c1)
m2 = Machine(name="host2", cpu=c2)
i1 = Interface(hw_ent=m1)
i2 = Interface(hw_ent=m2)
session.add_all([c1, c2, m1, m2, i1, i2])

session.commit()

cpuq = session.query(Cpu.id).filter_by(name="intel")

q = session.query(Machine)
q = q.order_by(HardwareEntity.name)
q = q.filter(Machine.cpu_id.in_(cpuq.subquery()))
q = q.options(subqueryload('interfaces'))

q.all()
