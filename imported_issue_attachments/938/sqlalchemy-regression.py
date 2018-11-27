from sqlalchemy import __version__ as sqlalchemy_version

print 'SQLAlchemy version "%s"' % sqlalchemy_version

from sqlalchemy import *
from sqlalchemy.orm import *

metadata = MetaData()

users_table = Table('users', metadata,
                   Column('id', Integer, primary_key=True),
                   Column('name', String(40)),
                   Column('fullname', String(100)),
                   Column('password', String(15)))

addresses_table = Table('addresses', metadata,
                        Column('id', Integer, primary_key=True),
                        Column('email_address', String(100), nullable=False),
                        Column('user_id', Integer, ForeignKey('users.id')))

class User(object):
    pass

class Address(object):
    pass

mapper(User, users_table, properties={
    'addresses': relation(Address, backref='user', lazy='dynamic')
    })

mapper(Address, addresses_table)

metadata.bind = 'sqlite:///'
metadata.create_all()

def populate():
    session = create_session(metadata.bind)
    user = User()
    user.name = 'joe'
    user.fullname = 'Joe User'
    user.password = 'Joe\'s secret'
    address = Address()
    address.email_address = 'joe@joesdomain.example'
    address.user = user
    session.save(user)
    session.flush()

# The following three "query" functions essentially do the same thing.
# "query1" uses a temporary variable "user", while "query2" does not.
# "query3" uses a temporary variable just like "query1", but
# eventually uses the same expression as "query2" as return value,
# hence, never actually utilizing the temporary variable.

# "query2" returns an incorrect (empty) result set as of SQLAlchemy
# "trunk" revision 4066.

def query1():
    session = create_session(metadata.bind)
    user = session.query(User).first()
    return user.addresses.all()

def query2():
    session = create_session(metadata.bind)
    return session.query(User).first().addresses.all()

def query3():
    session = create_session(metadata.bind)
    user = session.query(User).first()
    return session.query(User).first().addresses.all()

populate()
print [ a.email_address for a in query1() ]
print [ a.email_address for a in query2() ]
print [ a.email_address for a in query3() ]
