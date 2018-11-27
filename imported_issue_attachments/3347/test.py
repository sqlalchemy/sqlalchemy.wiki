#! /usr/bin/env python

from sqlalchemy import (create_engine, Column, Integer, String, Sequence,
                        ForeignKey)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import (sessionmaker, joinedload, subqueryload, relation,
                            backref)

engine = create_engine('sqlite://', echo=True)
Session = sessionmaker(bind=engine)
session = Session()

Base = declarative_base()


class Branch(Base):
    __tablename__ = 'branch'
    id = Column(Integer, Sequence('branch_id_seq'), primary_key=True)

    name = Column(String)


class DnsRecord(Base):
    __tablename__ = 'dns_record'
    id = Column(Integer, Sequence('dns_record_id_seq'), primary_key=True)


class Machine(Base):
    __tablename__ = 'machine'
    id = Column(Integer, Sequence('machine_id_seq'), primary_key=True)
    primary_name_id = Column(ForeignKey(DnsRecord.id), nullable=True)

    primary_name = relation(DnsRecord)


class Host(Base):
    __tablename__ = 'host'
    id = Column(Integer, ForeignKey(Machine.id), primary_key=True)
    branch_id = Column(Integer, ForeignKey(Branch.id), nullable=False)

    machine = relation(Machine, innerjoin=True)
    branch = relation(Branch, innerjoin=True)


class Service(Base):
    __tablename__ = 'service'
    id = Column(Integer, Sequence('service_id_seq'), primary_key=True)


class ServiceServer(Base):
    __tablename__ = 'service_server'
    id = Column(Integer, Sequence('service_server_id_seq'), primary_key=True)
    service_id = Column(Integer, ForeignKey(Service.id), nullable=False)
    host_id = Column(Integer, ForeignKey(Host.id))

    service = relation(Service, innerjoin=True, backref=backref('servers'))
    host = relation(Host)

Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

b = Branch(name='foo')
session.add(b)
m = Machine(primary_name=DnsRecord())
session.add(m)
h = Host(branch=b, machine=m)
session.add(h)
s = Service()
session.add(s)
s.servers.append(ServiceServer(host=h))
session.commit()

q = session.query(Service)
q = q.options(subqueryload('servers'),
              joinedload('servers.host'),
              joinedload('servers.host.branch'),
              joinedload('servers.host.machine'),
              joinedload('servers.host.machine.primary_name'))
q.all()

# WRONG subselect:
# (SELECT dns_record_1.id AS dns_record_1_id, branch_1.id AS branch_1_id, branch_1.name AS branch_1_name
#  FROM dns_record AS dns_record_1 JOIN branch AS branch_1 ON branch_1.id = host.branch_id, host)
