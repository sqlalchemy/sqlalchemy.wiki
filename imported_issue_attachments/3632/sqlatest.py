#!/usr/bin/env python
"""Describe file"""
import pickle
from sqlalchemy import create_engine, MetaData, Column, Integer
from sqlalchemy.ext.automap import automap_base


def name_for_scalar_relationship(base, local_cls, referred_cls, constraint):
    return constraint.referred_table.name + "_"


def name_for_collection_relationship(base, local_cls, referred_cls, constraint):
    return constraint.table.name + "_c_"


engine = create_engine('mysql+pymysql://root:@localhost/test', echo=True)

engine.execute("""
drop table if exists site;
drop table if exists server;
CREATE TABLE `server` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `tag` varchar(32) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `tag` (`tag`)
);
CREATE TABLE `site` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `tag` varchar(32) NOT NULL,
  `server` bigint(20) unsigned NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `site_tag` (`tag`),
  KEY `site_server` (`server`),
  CONSTRAINT `site_server` FOREIGN KEY (`server`) REFERENCES `server` (`id`)
);
""")

metadata = MetaData()
metadata.reflect(engine)

m2 = MetaData()
[t.tometadata(m2) for t in metadata.tables.values()]
metadata = m2
# NOTE if you comment this next line, this works
metadata = pickle.loads(pickle.dumps(m2))

Base = automap_base(metadata=metadata)
Base.__table_args__ = {'extend_existing':True}

class Server(Base):
    __tablename__ = 'server'
    id = Column('id', Integer, primary_key=True)

class Site(Base):
    __tablename__ = 'site'
    id = Column('id', Integer, primary_key=True)

Base.prepare(
    engine,
    name_for_scalar_relationship=name_for_scalar_relationship,
    name_for_collection_relationship=name_for_collection_relationship,
)

u = Server()

