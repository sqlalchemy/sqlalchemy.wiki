from sqlalchemy import *

metadata = BoundMetaData('mssql://pythonweb:XXXXXX./giitr')
#metadata = BoundMetaData('sqlite:///:memory:')

tsr = Table('tsr', metadata,
    Column('id', Unicode(20), primary_key=True),
    Column('name', Unicode(length=1000)))
    
class Tsr(object):
    def __str__(self):
        return self.name

contact = Table('contact', metadata,
    Column('id', Integer, primary_key=True),
    Column('tsrid', Unicode(length=20), ForeignKey('tsr.id')),
    Column('staffid', Unicode(length=20)))

class Contact(object):
    pass

mapper(Contact, contact)
mapper(Tsr, tsr, properties={'contacts':relation(Contact)})


tsr.create()
contact.create()

session = create_session()
t = Tsr()
t.id = 'abc'
session.save(t)
c = Contact()
c.tsrid='abc'
c.staffid='fred'
session.save(c)
session.flush()

query = session.query(Tsr)
t = query.get('abc')
print t.contacts

contact.drop()
tsr.drop()
