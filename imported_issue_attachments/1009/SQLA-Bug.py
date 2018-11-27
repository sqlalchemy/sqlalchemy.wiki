#!/usr/bin/env python
#
# RuntimeError: maximum recursion depth exceeded  (BUG)
#

from sqlalchemy import create_engine
from sqlalchemy import Table, Column, Integer, String, MetaData, ForeignKey
from sqlalchemy.orm import mapper, sessionmaker, clear_mappers, relation

#
# UserVOs.py
#
class User(object):
    def __init__(self, username, password, givenName=None, surname=None):
        self._username = username
        self._password = password
        self._givenName = givenName
        self._surname = surname

    def __repr__(self):
        return "<User('%s', '%s', '%s', '%s')>" % \
               (self._username, self._password, self._givenName, self._surname)


class Address(object):
    def __init__(self, addressLine1=None, addressLine2=None, city=None,
                 state=None, zipCode=None, country=None, email=None):
        self._addressLine1 = addressLine1
        self._addressLine2 = addressLine2
        self._city = city
        #self._area = state    # This works
        self._state = state    # This is broken
        self._zip = zipCode
        self._country = country
        self._email = email

    def __repr__(self):
        return "<Address('%s', '%s', '%s', '%s', '%s', '%s', '%s')>" % \
               (self._addressLine1,
                self._addressLine2,
                self._city,
                #self._area,    # This works
                self._state,    # This is broken
                self._zip,
                self._country,
                self._email)

engine = create_engine('sqlite:///user.db', echo=False)

metadata = MetaData()

users_table = Table('users', metadata,
                    Column('id', Integer, primary_key=True),
                    Column('username', String(40)),
                    Column('password', String(15)),
                    Column('givenName', String(100)),
                    Column('surname', String(100))
                    )

addresses_table = Table('addresses', metadata,
                        Column('id', Integer, primary_key=True),
                        Column('user_id', Integer, ForeignKey('users.id')),
                        Column('addressLine1', String(100)),
                        Column('addressLine2', String(100)),
                        Column('city', String(25)),
                        #Column('area', String(15)),  # This works
                        Column('state', String(15)),  # This is broke
                        Column('zip', String(9)),
                        Column('country', String(100)),
                        Column('email', String(100), nullable=False)
                        )

metadata.create_all(engine)

# Relate the addresses table to the users table
props = {'addresses': relation(Address, backref='user')}
mapper(User, users_table, column_prefix='_', properties=props)
mapper(Address, addresses_table, column_prefix='_')

Session = sessionmaker(bind=engine, autoflush=True, transactional=True)
session = Session()

# Make some addresses on a new user.
jack = User('jbean', 'password', givenName='Jack', surname='Bean')
addr = Address(email='jack@google.com')
jack.addresses.append(addr)
addr = Address(email='j25@yahoo.com')
jack.addresses.append(addr)
session.save(jack)

# Dump the first address and the user.
print "Start dump..."
print jack.addresses[0]
print jack.addresses[0].user
print jack.addresses[1]
print jack.addresses[1].user
print session.query(User).filter_by(_username='jbean').one()
print "...End dump"

session.commit()
session.close()
clear_mappers()
