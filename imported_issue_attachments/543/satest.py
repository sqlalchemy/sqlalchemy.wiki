#!/usr/bin/env python

from __future__ import absolute_import

import os.path
import sys

from sqlalchemy import *

SQLITE0 = '/tmp/sqlite0'
SQLITE1 = '/tmp/sqlite1'

if os.path.exists(SQLITE0):
    print 'sqlite0 already exists'
    sys.exit(1)
if os.path.exists(SQLITE1):
    print 'sqlite1 already exists'
    sys.exit(1)

metadata = MetaData()
#metadata = BoundMetaData('sqlite://')
sqlite0 = BoundMetaData('sqlite:///' + SQLITE0)
sqlite0.engine.echo = True
sqlite1 = BoundMetaData('sqlite:///' + SQLITE1)
sqlite1.engine.echo = True

user_table = Table('user', metadata,
    Column('user_id', Integer, primary_key=True),
    Column('username', String(255), nullable=False),
)

item_table = Table('item', metadata,
    Column('item_id', Integer, primary_key=True),
    Column('description', String(255), nullable=False),
)

purchase_table = Table('purchase', metadata,
    Column('user_id', Integer, ForeignKey('user.user_id'), primary_key=True),
    Column('item_id', Integer, ForeignKey('item.item_id'), primary_key=True),
)

for table in metadata.table_iterator():
    table.tometadata(sqlite0)
    table.tometadata(sqlite1)

#metadata.create_all()
sqlite0.create_all()
sqlite1.create_all()

class User(object):
    pass

class Item(object):
    pass

class Purchase(object):
    pass
    
#mapper(User, metadata.tables['user'])
#mapper(Item, metadata.tables['item'])
#mapper(Purchase, metadata.tables['purchase'])

for name, meta in (('sqlite0', sqlite0), ('sqlite1', sqlite1)):
    mapper(User, meta.tables['user'], entity_name=name)
    mapper(Item, meta.tables['item'], entity_name=name)
    mapper(Purchase, meta.tables['purchase'], entity_name=name)

for name in ('sqlite0', 'sqlite1'):
    user_mapper = class_mapper(User, entity_name=name)
    item_mapper = class_mapper(Item, entity_name=name)
    purchase_mapper = class_mapper(Purchase, entity_name=name)
    purchase_mapper.add_property('user', relation(user_mapper))
    purchase_mapper.add_property('item', relation(item_mapper))
    user_mapper.add_property('purchased', relation(purchase_mapper, cascade='all, delete-orphan'))

session = create_session(echo_uow=True)

user = User()
user.username = 'fred'
session.merge(user, entity_name='sqlite0')
session.merge(user, entity_name='sqlite1')
session.flush()

item = Item()
item.description = 'Stuff'
session.merge(item, entity_name='sqlite0')
session.merge(item, entity_name='sqlite1')
session.flush()

query = session.query(User, entity_name='sqlite0')
user = query.get_by(username='fred')
query = session.query(Item, entity_name='sqlite0')
item = query.get_by(description='Stuff')
purchase = Purchase()
purchase.user = user
purchase.item = item
user.purchased.append(purchase)
session.merge(user, entity_name='sqlite0')
session.merge(user, entity_name='sqlite1')
session.flush()
