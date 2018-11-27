# -*- coding: cp1251 -*-

import sqlalchemy

db = sqlalchemy.create_engine('sqlite://', echo=False, echo_uow=False,
    convert_unicode=True, client_encoding='cp1251')

# a table to store companies
#companies = sqlalchemy.Table('companies', db, 
#    sqlalchemy.Column('company_id', sqlalchemy.Integer, primary_key=True),
#    sqlalchemy.Column('name', sqlalchemy.String(50)))

# Alternate table definition for unicode column type test

companies = sqlalchemy.Table('companies', db, 
    sqlalchemy.Column('company_id', sqlalchemy.Integer, primary_key=True),
    sqlalchemy.Column('name', sqlalchemy.Unicode(50)))
    
class Company(object):
    pass

sqlalchemy.assign_mapper(Company, companies)

companies.create()

# Company(name=u'Some text in cp1251 encoding')
# This lines works perfectly, unicode object is automatically encoded to
# utf8 before going to database
Company(name=u'Какой-то текст в кодировке cp1251')

# This line still works fine:
# It goes to database as is, i.e. as a string and when decoded
# it is a valid utf8 that can be converted to unicode without
# problems
Company(name='Some text in ascii')

# And this line causes problems:
# It goes to database as is, i.e. as a string and when
Company(name='Какой-то текст в кодировке cp1251')

sqlalchemy.objectstore.commit()

sqlalchemy.objectstore.clear()


c = Company.get(1)
print type(c.name)


c = Company.get(2)
# Now we get something funny. We specified name as a string during
# object creation and get it out of database as Unicode.
print type(c.name)

# And this line will crash interpeter because sqlalchemy tries to convert it
# name to Unicode as it was an utf8 and it is not. It is still in cp1251 
# encoding
c2 = Company.get(3)

print c2.name.encode('cp866')

print 'Done'

