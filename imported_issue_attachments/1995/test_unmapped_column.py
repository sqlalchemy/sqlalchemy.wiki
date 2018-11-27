import unittest

from sqlalchemy.schema import Table
from sqlalchemy.schema import Column
from sqlalchemy.schema import MetaData
from sqlalchemy.types import Integer
from sqlalchemy.orm import mapper
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

metadata = MetaData()

atable = Table('a', metadata,
               Column('id', Integer(), primary_key=True),
               Column('x', Integer(), nullable=False, server_default='0'),
               Column('y', Integer(), nullable=False, default=0))

class AWithX(object):
    pass

class AWithY(object):
    pass

mapper(AWithX, atable,
       include_properties=['id', 'x'])

mapper(AWithY, atable,
       include_properties=['id', 'y'])

engine = create_engine('sqlite://')
metadata.create_all(engine)
Session = sessionmaker(bind=engine)

def create_one(cls):
    session = Session()
    newobj = cls()
    session.add(newobj)
    session.commit()

def test_create_awithx():
    create_one(AWithX)

def test_create_awithy():
    create_one(AWithY)
