"""SQLAlchemy Metadata and Session object"""
from sqlalchemy import MetaData, create_engine
from sqlalchemy.orm import scoped_session, sessionmaker, eagerload
from sqlalchemy import Table, Column, orm, ForeignKey
from sqlalchemy.types import String, Integer

import pickle

import logging

logging.basicConfig()
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)
logging.getLogger('sqlalchemy.orm.unitofwork').setLevel(logging.DEBUG)

from sqlite3 import dbapi2 as sqlite
engine = create_engine('sqlite:///userfoods.db', module=sqlite)
Session = scoped_session(sessionmaker(bind=engine))
metadata = MetaData(bind=engine)

class User(object):
    def __init__(self, username=None):
        self.username = username

class UserFruit(object):
    def __init__(self, name=None, user_id=None):
        self.name = name
        self.user_id = user_id

class UserVegetable(object):
    def __init__(self, name=None, user_id=None):
        self.name = name
        self.user_id = user_id

class UserFruitConsume(object):
    def __init__(self, user_id=None, fruit_id=None):
        self.user_id = user_id
        self.fruit_id = fruit_id

users_table = Table('users', metadata,
    Column('user_id', Integer, primary_key=True),
    Column('username', String(32)),
)

user_fruits_table = Table('user_fruits', metadata,
    Column('fruit_id', Integer, primary_key=True),
    Column('name', String(32)),
    Column('user_id', Integer, ForeignKey('users.user_id')),
)

user_vegetables_table = Table('user_vegetables', metadata,
    Column('fruit_id', Integer, primary_key=True),
    Column('name', String(32)),
    Column('user_id', Integer, ForeignKey('users.user_id')),
)

user_fruit_consumes_table = Table('user_fruit_consumes', metadata,
    Column('consume_id', Integer, primary_key=True),
    Column('user_id', Integer, ForeignKey('users.user_id')),
    Column('fruit_id', Integer, ForeignKey('user_fruits.fruit_id')),
)

orm.mapper(User, users_table, properties={
    'fruits':orm.relation(UserFruit, cascade='all'),
    'vegetables':orm.relation(UserVegetable, cascade='all'),
    'eaten_fruits':orm.relation(UserFruitConsume, cascade='all'),
})
orm.mapper(UserFruit, user_fruits_table)
orm.mapper(UserVegetable, user_vegetables_table)
orm.mapper(UserFruitConsume, user_fruit_consumes_table, properties={
    'fruit':orm.relation(UserFruit, uselist=False),
})

# create tables
metadata.create_all()

# create user object
user = User('mikey')
Session.add(user)
Session.commit()

# add some stuff
apple = UserFruit('Apple', user.user_id)
Session.add_all([
    apple,
    UserFruit('Orange', user.user_id),
    UserVegetable('Broccoli', user.user_id),
    UserVegetable('Green Beans', user.user_id),
])
Session.commit()

user = Session.query(User).\
    options(eagerload('fruits'),
        eagerload('vegetables'),
        eagerload('eaten_fruits')).\
    filter(User.username=='mikey').first()

print '\n\n---- Eagerloads working properly! ----\n\n'
print user.fruits
print user.vegetables

# storage area for stored object
pdata = pickle.dumps(user)
user = Session.merge(pickle.loads(pdata), load=False)

print '\n\n---- Notice eagerloads still working after merge! ----\n\n'
print user.fruits
print user.vegetables

Session.add(UserFruitConsume(user.user_id, apple.fruit_id))

print '\n\n---- The bug happens here! ----\n\n'
Session.commit()

print '\n\n---- Notice how things are NOT eagerloaded! ----\n\n'
print user.fruits
print user.vegetables