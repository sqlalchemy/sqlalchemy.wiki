from sqlalchemy import *
from sqlalchemy.ext.assignmapper import assign_mapper

import sqlalchemy
from sqlalchemy.ext import activemapper, sessioncontext

engine = None

def create_engine():
    global engine
    engine = sqlalchemy.create_engine('sqlite://')
    metadata.connect(engine)

def create_session():
    return sqlalchemy.create_session(bind_to=engine)

metadata = activemapper.metadata
create_engine()
session = activemapper.Objectstore(create_session)
activemapper.objectstore = session
    
##########################################################################
# Classes
##########################################################################

# BaseItem is a polymorphic class with one child class, Item. (In the real
# application there are additional child classes.)
class BaseItem(object): pass
class Item(BaseItem): pass

# Collection represents a group of BaseItem.        
class Collection(object): pass

# Represents the many-to-many relationship between BaseItem and Collection.
class BaseItemCollection(object): pass

##########################################################################
# Tables
##########################################################################

base_item_table = Table(
    'base_item', metadata,
    Column('id', Integer, primary_key=True),
    Column('child_name', String(255), default=None))

item_table = Table(
    'item', metadata,
    Column('id', Integer, ForeignKey('base_item.id'), primary_key=True),
    Column('dummy', Integer, default=0)) # Dummy column to avoid weird insert problems

base_item_collection_table = Table(
    'base_item_collection', metadata,
    Column('id', Integer, primary_key=True),
    Column('item_id', Integer, ForeignKey('base_item.id')),
    Column('collection_id', Integer, ForeignKey('collection.id')))

collection_table = Table(
    'collection', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', Unicode(255)))

##########################################################################
# Mappings
##########################################################################

item_join = polymorphic_union( {
    'BaseItem':base_item_table.select(base_item_table.c.child_name=='BaseItem'),
    'Item':base_item_table.join(item_table),
    }, None, 'item_join')

base_item_mapper = assign_mapper(
    session.context, BaseItem, base_item_table,
    select_table=item_join,
    polymorphic_on=base_item_table.c.child_name,
    polymorphic_identity='BaseItem',
    properties=dict(collections=relation(Collection, secondary=base_item_collection_table)))

assign_mapper(
    session.context, Item, item_table,
    inherits=base_item_mapper,
    polymorphic_identity='Item')

assign_mapper(session.context, Collection, collection_table, properties=dict(
    items=relation(BaseItem, secondary=base_item_collection_table)))

assign_mapper(session.context, BaseItemCollection, base_item_collection_table)

import sys

for t in metadata.tables.values():
    t.create()

i = Item()
