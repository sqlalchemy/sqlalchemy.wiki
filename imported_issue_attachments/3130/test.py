#! /usr/bin/env python

from sqlalchemy import (create_engine, Column, Integer, String, Sequence,
                        ForeignKey)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relation

engine = create_engine('sqlite://', echo=True)
Session = sessionmaker(bind=engine)
session = Session()

Base = declarative_base()

class Host(Base):
    __tablename__ = 'host'
    id = Column(Integer, Sequence('host_id_seq'), primary_key=True)

class Cluster(Base):
    __tablename__ = 'cluster'
    id = Column(Integer, Sequence('cluster_id_seq'), primary_key=True)

class Holder(Base):
    __tablename__ = 'holder'
    id = Column(Integer, Sequence('resholder_id_seq'), primary_key=True)
    host_id = Column(Integer, ForeignKey(Host.id), nullable=True)
    cluster_id = Column(Integer, ForeignKey(Cluster.id), nullable=True)

    host = relation(Host)
    cluster = relation(Cluster)

class Resource(Base):
    __tablename__ = 'resource'
    id = Column(Integer, Sequence('resource_id_seq'), primary_key=True)
    holder_id = Column(Integer, ForeignKey(Holder.id), nullable=False)
    resource_type = Column(String, nullable=False)

    holder = relation(Holder)

    __mapper_args__ = {'polymorphic_on': resource_type}

class Share(Resource):
    __tablename__ = 'share'
    resource_id = Column(Integer, ForeignKey(Resource.id), primary_key=True)

    __mapper_args__ = {'polymorphic_identity': 'share'}

class VirtualMachine(Resource):
    __tablename__ = 'virtual_machine'
    resource_id = Column(Integer, ForeignKey(Resource.id), primary_key=True)
    host_id = Column(Integer, ForeignKey(Host.id), nullable=False)

    host = relation(Host)

    __mapper_args__ = {'polymorphic_identity': 'virtual_machine'}

class Disk(Base):
    __tablename__ = 'disk'
    id = Column(Integer, Sequence('disk_id_seq'), primary_key=True)
    host_id = Column(Integer, ForeignKey(Host.id), nullable=False)
    backing_store_id = Column(Integer, ForeignKey(Resource.id), nullable=True)

    host = relation(Host)
    backing_store = relation(Resource)

Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

c = Cluster()
cr = Holder(cluster=c)
s = Share(holder=cr)

h = Host()
hr = Holder(host=h)
d = Disk(host=h, backing_store=s)
vm = VirtualMachine(host=h, holder=cr)

session.add_all([c, cr, s, h, hr, d, vm])
session.commit()

subq = session.query(Share.resource_id).subquery()

query = session.query(Cluster).join(Holder, VirtualMachine, Host, Disk)
query = query.filter(Disk.backing_store_id.in_(subq))

assert len(query.all()) == 1
