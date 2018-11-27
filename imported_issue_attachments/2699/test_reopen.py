#! /usr/bin/env python

from sqlalchemy import (create_engine, Column, Integer, MetaData, ForeignKey,
                        Sequence, String)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import (sessionmaker, relation, subqueryload,
                            contains_eager, aliased)

engine = create_engine('sqlite://', echo=True)
Session = sessionmaker(bind=engine)
session = Session()

Base = declarative_base()

class DnsDomain(Base):
    __tablename__ = "dns_domain"
    id = Column(Integer, Sequence('domain_seq'), primary_key=True)

class Fqdn(Base):
    __tablename__ = "fqdn"
    id = Column(Integer, Sequence('fqdn_seq'), primary_key=True)
    dns_domain_id = Column(Integer, ForeignKey("dns_domain.id"), nullable=False)
    dns_domain = relation(DnsDomain)

class DnsRecord(Base):
    __tablename__ = "dns_record"
    id = Column(Integer, Sequence('dns_seq'), primary_key=True)
    record_type = Column(String, nullable=False)
    fqdn_id = Column(Integer, ForeignKey("fqdn.id"), nullable=False)
    fqdn = relation(Fqdn)

    __mapper_args__ = {"polymorphic_on": record_type}

class Alias(DnsRecord):
    __tablename__ = "alias"
    dns_record_id = Column(Integer, ForeignKey("dns_record.id"),
                           primary_key=True)
    target_id = Column(Integer, ForeignKey("fqdn.id"), nullable=False)

    target = relation(Fqdn, primaryjoin=target_id == Fqdn.id)

    __mapper_args__ = {"polymorphic_identity": "alias"}

class HardwareEntity(Base):
    __tablename__ = "hw_ent"

    id = Column(Integer, Sequence('hw_ent_seq'), primary_key=True)
    primary_name_id = Column(Integer, ForeignKey("dns_record.id"),
                             nullable=True)
    primary_name = relation(DnsRecord, backref='hw_ent')

Base.metadata.create_all(engine)

d = DnsDomain()
f1 = Fqdn(dns_domain=d)
f2 = Fqdn(dns_domain=d)
a = Alias(fqdn=f1, target=f2)

session.add_all([d, f1, f2, a])

session.commit()

target_dom = session.query(DnsDomain).first()

q = session.query(DnsRecord)
q = q.with_polymorphic('*')
q = q.join((Fqdn, DnsRecord.fqdn_id == Fqdn.id))
q = q.options(contains_eager('fqdn'))

TargetFqdn = aliased(Fqdn)
q = q.join((TargetFqdn, Alias.target_id == TargetFqdn.id))
q = q.filter(TargetFqdn.dns_domain == target_dom)
q = q.options(subqueryload('hw_ent'))
q.all()
