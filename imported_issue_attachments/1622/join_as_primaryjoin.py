from sqlalchemy import create_engine, Table, Column, Integer, Unicode, Boolean, MetaData, ForeignKey
from sqlalchemy.orm import mapper, relation, sessionmaker, backref, join, class_mapper
from sqlalchemy.exceptions import IntegrityError
from sqlalchemy.sql import and_
from sqlalchemy.ext.associationproxy import association_proxy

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

    def __init__(self, address):
        self.address = address

contact_addresses = Table('contact_addresses',
                          metadata,
                          Column('id', Integer, primary_key=True),
                          Column('address', Unicode(50)))


class PersonContactAddresses(object):

    def __init__(self, person, contact_address, primary):
        self.person = person
        self.contact_address = contact_address
        self.primary = primary   

person_contact_addresses = Table('person_contact_addresses',
                                 metadata,
                                 Column('id', Integer, primary_key=True),
                                 Column('person_id', Integer, ForeignKey('persons.id')),
                                 Column('contact_address_id', Integer, ForeignKey('contact_addresses.id')),
                                 Column('primary', Boolean))

mapper(Person, persons)
mapper(ContactAddress, contact_addresses)
mapper(PersonContactAddresses, person_contact_addresses, properties=
       {'person': relation(Person, backref=backref('contact_addresses_assoc')),
        'contact_address': relation(ContactAddress, backref=backref('persons_assoc'))})
   
primary_addr_join = join(Person, PersonContactAddresses, and_(Person.id==PersonContactAddresses.person_id, PersonContactAddresses.primary==True))
class_mapper(Person).add_property('primary_address_via_join',
                                 relation(ContactAddress,
                                          primaryjoin=primary_addr_join,
                                          secondary=person_contact_addresses))

class_mapper(Person).add_property('primary_address_via_and',
                                 relation(ContactAddress,
                                          primaryjoin=and_(Person.id==PersonContactAddresses.person_id, PersonContactAddresses.primary==True),
                                          secondary=person_contact_addresses))

if __name__ == '__main__':
       
    metadata.create_all(db_engine)
    s=sessionmaker(bind=db_engine)()
    try:
        john = Person(u'John Smith')
        jane = Person(u'Jane Smith')
        addr1 = ContactAddress(u'Main Street #1')
        addr2 = ContactAddress(u'Main Street #2')

        john_addr1 = PersonContactAddresses(john, addr1, True)
        john_addr2 = PersonContactAddresses(john, addr2, False)
        jane_addr1 = PersonContactAddresses(jane, addr1, True)
               
        s.add_all([john, jane, addr1, addr2, john_addr1, john_addr2, jane_addr1])
        s.commit()

        assert addr1 in john.primary_address_via_and
        assert addr1 in john.primary_address_via_join #This throws an error

    finally:
        db_engine.echo = False
        s.close()
        metadata.drop_all(db_engine)
