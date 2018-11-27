from sqlalchemy import create_engine, Table, Column, Integer, Unicode, Boolean, MetaData, ForeignKey
from sqlalchemy.orm import mapper, relation, sessionmaker, backref, class_mapper, eagerload
from sqlalchemy.sql import and_

DB_URI='postgres://postgres@localhost/postgres' #Replace this accordingly
db_engine=create_engine(DB_URI, echo=True)
metadata = MetaData()


class Person(object):
    def __init__(self, name):
        self.name = name

persons = Table('persons',
                metadata,
                Column('id', Integer, primary_key=True),
                Column('name', Unicode(50)))


class ContactAddress(object):
    def __init__(self, address, important):
        self.address = address
        self.important = important

contact_addresses = Table('contact_addresses',
                          metadata,
                          Column('id', Integer, primary_key=True),
                          Column('address', Unicode(50)),
                          Column('important', Boolean))

person_contact_addresses = Table('person_contact_addresses',
                                 metadata,
                                 Column('person_id', Integer, ForeignKey('persons.id'), primary_key=True),
                                 Column('contact_address_id', Integer, ForeignKey('contact_addresses.id'), primary_key=True))

mapper(Person, persons, properties={
    'addresses': relation(ContactAddress, secondary=person_contact_addresses, backref='parties')})
mapper(ContactAddress, contact_addresses)

#'important_address' gives us only person's address that has important==True
class_mapper(Person).add_property('important_address', relation(
    ContactAddress,
    primaryjoin=(persons.c.id==person_contact_addresses.c.person_id),
    secondary=person_contact_addresses,
    secondaryjoin=and_(person_contact_addresses.c.contact_address_id==contact_addresses.c.id, contact_addresses.c.important==True),
    viewonly=True,
    uselist=False))
#Notice that the real application assures there is at most one important address via business logic,
#so it's appropriate to specify uselist=False above

if __name__ == '__main__':
       
    metadata.create_all(db_engine)
    s=sessionmaker(bind=db_engine)()
    try:
        john = Person(u'John Smith')
        jane = Person(u'Jane Smith')
        addr1 = ContactAddress(u'Main Street #1', False)
        addr2 = ContactAddress(u'Main Street #2', True)
        john.addresses=[addr1, addr2]
        jane.addresses=[addr1]
        s.add_all([john, jane, addr1, addr2])
        s.commit()

        persons = s.query(Person).all()
        assert persons[0].important_address is not None
        assert persons[1].important_address is None
        s.expunge_all()
        persons_eagerload = s.query(Person).options(eagerload('important_address')).all()
        assert persons_eagerload[0].important_address is not None
        
    finally:
        db_engine.echo = False
        s.close()
        metadata.drop_all(db_engine)
