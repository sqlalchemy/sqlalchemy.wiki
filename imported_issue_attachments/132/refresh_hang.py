#!/usr/bin/env python
from sqlalchemy import *
db = engine.create_engine('sqlite', {'filename':':memory:'},echo='debug')

# a table to store users
users = Table('users', db,
    Column('id', Integer, primary_key = True),
    Column('user_name', String(40)),
    Column('password', String(80))
)

# a table that stores mailing addresses associated with a specific user
addresses = Table('addresses', db,
    Column('id', Integer, primary_key = True),
    Column('user_id', Integer, ForeignKey("users.id")),
    Column('street', String(100)),
    Column('city', String(80)),
    Column('state', String(2)),
    Column('zip', String(10))
)

for t in users, addresses:
    t.create()

class User(object):
    def __init__(self, user_name = None, password = None):
        self.user_name = user_name
        self.password = password
        
class Address(object):
    def __init__(self, street=None, city=None, state=None, zip=None):
        self.street = street
        self.city = city
        self.state = state
        self.zip = zip

assign_mapper(Address, addresses)

assign_mapper(User, users, properties = dict(addresses=relation(Address.mapper,private=True,lazy=False,backref='user')) )


u=User('justin')
u.addresses.append(Address('foo','bar','baz','12345'))
objectstore.commit()
objectstore.clear()
u = User.mapper.selectfirst()
print u.user_name

#ok so far
u.expire()        #hangs when
print u.user_name #this line runs

u.refresh() #hangs
