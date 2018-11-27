from sqlalchemy import __version__ as sqlalchemy_version

print 'SQLAlchemy version "%s"' % sqlalchemy_version

from sqlalchemy import *
from sqlalchemy.orm import *

metadata = MetaData()

users_table = Table('users', metadata,
                    Column('id', Integer, primary_key=True),
                    Column('name', String(40)))

addresses_table = Table('addresses', metadata,
                        Column('id', Integer, primary_key=True),
                        Column('email', String(100), nullable=False),
                        Column('user_id', Integer, ForeignKey('users.id')))

class User(object):
    pass

class Address(object):
    pass

mapper(Address, addresses_table)

# In the following relation definition, the combination of lazy=False
# and order_by using the class attribute "Address.email" (as opposed
# to the table column "addresses_table.c.email"), results in an
# exception when the relation is called into play further down.

# The following work-arounds have been found:
#
# 1) lazy != False
# 2) order_by == addresses_table.c.email
# 3) order_by == asc(Address.email)

mapper(User, users_table, properties={
    'addresses': relation(Address, backref='user', lazy=False,
                          order_by=Address.email)
    })

metadata.bind = 'sqlite:///'
metadata.create_all()

session = create_session(metadata.bind)

# As of SQLAlchemy "trunk" revision 4067, the following line will cause
# AttributeError: 'InstrumentedAttribute' object has no attribute '_clone'

user = session.query(User).first()
