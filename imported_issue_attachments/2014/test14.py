#! /usr/bin/env python

from sqlalchemy import (create_engine, Table, Column, Integer, MetaData,
                        ForeignKey, Sequence, String)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import (sessionmaker, relation, backref, contains_eager,
                            subqueryload_all)

engine = create_engine('sqlite://', echo=True)
Session = sessionmaker(bind=engine)
session = Session()

Base = declarative_base()

class Domain(Base):
    __tablename__ = "domain"

    id = Column(Integer, Sequence('domain_seq'), primary_key=True)
    name = Column(String)

class DnsRecord(Base):
    __tablename__ = "dns_record"

    id = Column(Integer, Sequence('dns_record_seq'), primary_key=True)
    name = Column(String)
    type = Column(String)
    domain_id = Column(Integer, ForeignKey("domain.id"), nullable=False)

    domain = relation(Domain)

    __mapper_args__ = {"polymorphic_on": type}

class ARecord(DnsRecord):
    __tablename__ = "a_record"

    dns_record_id = Column(Integer, ForeignKey('dns_record.id'),
                           primary_key=True)
    ip = Column(Integer, nullable=False)

    __mapper_args__ = {"polymorphic_identity": "a_record"}

class Hardware(Base):
    __tablename__ = "hardware"

    id = Column(Integer, Sequence("hardware_seq"), primary_key=True)
    name = Column(String, nullable=False)
    type = Column(String, nullable=False)

    __mapper_args__ = {"polymorphic_on": type}

class Machine(Hardware):
    __tablename__ = "machine"

    hw_id = Column(Integer, ForeignKey("hardware.id"), primary_key=True)

    __mapper_args__ = {"polymorphic_identity": "machine"}

class Interface(Base):
    __tablename__ = "interface"

    id = Column(Integer, Sequence("interface_seq"), primary_key=True)
    name = Column(String, nullable=False)
    hw_id = Column(Integer, ForeignKey("hardware.id"), nullable=False)

    hardware = relation(Hardware, backref=backref('interfaces', cascade='all'))

class Assignment(Base):
    __tablename__ = "assignment"

    id = Column(Integer, Sequence('addr_seq'), primary_key=True)
    interface_id = Column(Integer, ForeignKey("interface.id"), nullable=False)
    ip = Column(Integer, nullable=False)

    interface = relation(Interface, lazy=False, uselist=False,
                         backref=backref("assignments", uselist=True,
                                         cascade="all, delete-orphan"))

    dns_records = relation(ARecord, lazy=True, uselist=True,
                           primaryjoin=ip == ARecord.ip,
                           foreign_keys=[ARecord.ip],
                           viewonly=True)

class HostName(Base):
    __tablename__ = "host_name"

    id = Column(Integer, Sequence("host_name_seq"), primary_key=True)
    hw_id = Column(Integer, ForeignKey("hardware.id"), nullable=False)
    dns_record_id = Column(Integer, ForeignKey("dns_record.id"), nullable=False)

    hardware = relation(Hardware, lazy=False, uselist=False, cascade=False,
                     backref=backref('host_name', uselist=False,
                                     cascade='all, delete-orphan'))

    dns_record = relation(DnsRecord, lazy=False, uselist=False, cascade="all")


Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

#----------------------
# Add minimal test data
#----------------------
d = Domain(name="foo.com")
a = ARecord(domain=d, name="test", ip=1)
m = Machine(name="test")
m.host_name = HostName(dns_record=a)
i = Interface(name="eth0", hardware=m)
i.assignments.append(Assignment(ip=1))

session.add_all([d, a, m, i])
session.commit()

#--------------------------------
# Construct the problematic query
#--------------------------------
q = session.query(Machine)

q = q.outerjoin(HostName, DnsRecord, Domain)
q = q.options(contains_eager("host_name"))
q = q.options(contains_eager("host_name.dns_record"))
q = q.options(contains_eager("host_name.dns_record.domain"))
q = q.order_by(DnsRecord.name, Domain.name)

q = q.options(subqueryload_all("interfaces.assignments.dns_records.domain"))

res = q.first()
print res.interfaces[0].assignments[0].dns_records[0].domain.name
