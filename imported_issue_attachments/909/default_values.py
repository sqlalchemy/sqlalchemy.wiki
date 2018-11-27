from sqlalchemy import *
from sqlalchemy.orm import *


engine = create_engine('sqlite:///:memory:', echo=True)
metadata = MetaData(engine)
Session = sessionmaker(bind=engine, autoflush=True, transactional=True)

base = Table(
  'base', metadata,
  Column('id', Integer, primary_key=True),
  Column('type', String(64))
  )

collection = Table(
  'collection', metadata,
  Column('id', Integer, primary_key=True)
  )

intermediate = Table(
  'intermediate', metadata,
  Column('collection', Integer, ForeignKey('collection.id')),
  Column('base', Integer, ForeignKey('base.id')),
  )

class Base(object):
  pass

class Collection(object):
  pass

mapper(Base, base)
mapper(Collection, collection, properties={
  'collection': relation(
    Base,
    primaryjoin=collection.c.id == intermediate.c.collection,
    secondaryjoin=intermediate.c.base == base.c.id,
    secondary=intermediate,
    ),
  })

metadata.create_all()

collection = Collection()
collection.collection.append(Base())
collection.collection.append(Base())

session = Session()
session.save(collection)
session.commit()
