# -*- coding: utf-8 -*-
# <nbformat>3.0</nbformat>

# Comment
from sqlalchemy import Table, MetaData, Column, ForeignKey, Float, Integer, String, Enum, Date
from sqlalchemy.orm import relationship, backref
from sqlalchemy.ext.declarative import declarative_base


Base = declarative_base()


class Entity(Base):
    __tablename__ = 'entity'
    
    id = Column(Integer, primary_key=True)
    name = Column(String)
    entity_type = Column('type',String)

    __mapper_args__ = {
        'polymorphic_identity':'entity',
        'polymorphic_on':entity_type,
        }

    
class Asset(Entity):    
    __tablename__ = 'asset'
    
    id = Column('entity_id',Integer, ForeignKey('entity.id'), primary_key=True)
    asset_type = Column('asset_type',String)
    
    __mapper_args__ = {
        'polymorphic_identity':'asset',
        'polymorphic_on':asset_type,
        }


class Listed(Asset):
    __tablename__ = 'listed'

    id = Column('asset_entity_id',Integer, ForeignKey('asset.entity_id'), primary_key=True)
    ticker = Column(String)
    asset_class = Column(String)
 
    __mapper_args__ = {
        'polymorphic_identity':'listed',
        'polymorphic_on':asset_class,
        }


class Equity(Listed):

    __mapper_args__ = {
            'polymorphic_identity':'equity',
            }



# Create the engine and a session to talk to the `test` MySQL database
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
import types
engine = create_engine('mysql://justin:future@localhost/test')
session = Session(engine)


print 'Test 1'
entities = session.query(Entity)
for ent in entities:
    print '<Type:%s, entity_type:%s, asset_type:%s>' % (type(ent), ent.entity_type, ent.asset_type)
print 'Test 2'
entities = session.query(Asset)
for ent in entities:
    print '<Type:%s, entity_type:%s, asset_type:%s>' % (type(ent), ent.entity_type, ent.asset_type)
print 'Test 3'
entities = session.query(Listed)
for ent in entities:
    print '<Type:%s, entity_type:%s, asset_type:%s>' % (type(ent), ent.entity_type, ent.asset_type)

