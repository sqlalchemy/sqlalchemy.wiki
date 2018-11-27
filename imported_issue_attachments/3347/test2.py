#! /usr/bin/env python

from sqlalchemy import (create_engine, Column, Integer, String, Sequence,
                        ForeignKey)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, joinedload, relation, mapper
from sqlalchemy.sql import and_

engine = create_engine('sqlite://', echo=True)
Session = sessionmaker(bind=engine)
session = Session()

Base = declarative_base()

class Network(Base):
    __tablename__ = 'network'
    id = Column(Integer, Sequence('network_id_seq'), primary_key=True)


class DnsEnvironment(Base):
    __tablename__ = 'dns_environment'
    id = Column(Integer, Sequence('dns_environment_id_seq'), primary_key=True)


class Fqdn(Base):
    __tablename__ = 'fqdn'
    id = Column(Integer, Sequence('fqdn_id_seq'), primary_key=True)
    dns_environment_id = Column(Integer, ForeignKey(DnsEnvironment.id),
                                nullable=False)

    dns_environment = relation(DnsEnvironment, innerjoin=True)


class DnsRecord(Base):
    __tablename__ = 'dns_record'
    id = Column(Integer, Sequence('dns_record_id_seq'), primary_key=True)
    fqdn_id = Column(ForeignKey(Fqdn.id), nullable=False)
    dns_record_type = Column(String(32), nullable=False)

    fqdn = relation(Fqdn, lazy=False, innerjoin=True)

    __mapper_args__ = {'polymorphic_on': dns_record_type}


class ARecord(DnsRecord):
    __tablename__ = 'a_record'
    dns_record_id = Column(Integer, ForeignKey(DnsRecord.id), primary_key=True)
    ip = Column(Integer, nullable=False)
    network_id = Column(Integer, ForeignKey(Network.id), nullable=False)

    network = relation(Network, innerjoin=True)

    __mapper_args = {'polymorphic_identity': 'a_record'}


dns_fqdn_mapper = mapper(ARecord,
                         ARecord.__table__
                         .join(DnsRecord.__table__)
                         .join(Fqdn.__table__,
                               DnsRecord.__table__.c.fqdn_id == Fqdn.__table__.c.id),
                         properties={
                             'fqdn_id': [DnsRecord.__table__.c.fqdn_id, Fqdn.__table__.c.id],
                             'fqdn': relation(Fqdn, lazy=False, innerjoin=True,
                                              primaryjoin=ARecord.fqdn_id == Fqdn.id)
                         },
                         polymorphic_identity='a_record',
                         primary_key=ARecord.__table__.c.dns_record_id,
                         non_primary=True)


class RouterAddress(Base):
    __tablename__ = 'router_address'
    ip = Column(Integer, primary_key=True)
    network_id = Column(ForeignKey(Network.id), primary_key=True)
    dns_environment_id = Column(ForeignKey(DnsEnvironment.id), nullable=False)

    dns_records = relation(dns_fqdn_mapper, uselist=True,
                           primaryjoin=and_(network_id == ARecord.network_id,
                                            ip == ARecord.ip,
                                            dns_environment_id == Fqdn.dns_environment_id),
                           foreign_keys=[ARecord.ip, Fqdn.dns_environment_id],
                           viewonly=True)

Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

session.query(RouterAddress).options(joinedload('dns_records')).all()
