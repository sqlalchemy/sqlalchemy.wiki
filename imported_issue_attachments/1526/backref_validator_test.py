from sqlalchemy import create_engine, Table, Column, Integer, String, MetaData, ForeignKey
from sqlalchemy.orm import mapper, relation, sessionmaker
from sqlalchemy.orm.mapper import validates

DB_URI='postgres://postgres@localhost/postgres' #Replace this accordingly
db_engine=create_engine(DB_URI, echo=False)
metadata = MetaData()

fired = []

class Person(object):

    def __init__(self, name):
        self.name = name        

    @validates('addresses')
    def validate_addresses(self, key, addr):
        global fired
        fired.append('validate_addresses')
        return addr

persons = Table('persons',
                metadata,
                Column('id', Integer, primary_key=True),
                Column('name', String(100), nullable=False, unique=True))

class Address(object):

    def __init__(self, addr):
        self.addr = addr

    @validates('person')
    def validate_person(self, key, person):
        global fired
        fired.append('validate_person')
        return person

addresses = Table('addresses',
                  metadata,
                  Column('id', Integer, primary_key=True),
                  Column('addr', String(100), nullable=False, unique=True),
                  Column('person_id', Integer, ForeignKey('persons.id')))

mapper(Person, persons, properties={
       'addresses': relation(Address, backref='person')
       })
mapper(Address, addresses)


if __name__ == '__main__':
    metadata.create_all(db_engine)
    s=sessionmaker(bind=db_engine)()
    try:
       john = Person('John Doe')
       addr = Address('1234 Main Street')
       john.addresses.append(addr)
       assert fired == ['validate_addresses'] #Currently is ['validate_person', 'validate_addresses']
    finally:
        s.close()
        metadata.drop_all(db_engine)
