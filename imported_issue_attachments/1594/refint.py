#This test case shows that deleting objects via ORM fails to honor ondelete='RESTRICT'
#when the referencing column is not defined with nullable=False
from sqlalchemy import create_engine, Table, Column, Integer, Unicode, MetaData, ForeignKey
from sqlalchemy.orm import mapper, relation, sessionmaker
from sqlalchemy.exceptions import IntegrityError

DB_URI='postgres://postgres@localhost/postgres' #Replace this accordingly
db_engine=create_engine(DB_URI, echo=False)
metadata = MetaData()

class Country(object):

    def __init__(self, name):
        self.name = name

countries = Table('countries',
                  metadata,
                  Column('id', Integer, primary_key=True),
                  Column('name', Unicode(50)))

mapper(Country, countries)

class Person(object):

    def __init__(self, first_name, last_name, country):
        self.first_name = first_name
        self.last_name = last_name
        self.country = country

persons = Table('persons',
                metadata,
                Column('id', Integer, primary_key=True),
                Column('first_name', Unicode(50)),
                Column('last_name', Unicode(50)),
                Column('country_id', Integer, ForeignKey('countries.id', onupdate='CASCADE', ondelete='RESTRICT')))

mapper(Person, persons, properties={
    'country': relation(Country, backref='persons', passive_updates=True)})

def assertFails(error, func):
    """Asserts that func() will fail with error error. If func doesn't raise an error, or raises a different error, assert fails."""
    try:
        func()
    except error as e:
        pass
    else:
        assert False, 'Failed to raise error %s!' % error.__name__


if __name__ == '__main__':
       
    metadata.create_all(db_engine)
    s=sessionmaker(bind=db_engine)()
    try:
        canada = Country(u'Canada')
        usa = Country(u'USA')
        person = Person(u'John', u'Doe', usa)
        s.add_all([canada, usa, person])
        s.commit()

        #Deleting with SQL honors ondelete='RESTRICT'
        conn = db_engine.connect()
        assertFails(IntegrityError, lambda: conn.execute(countries.delete().where(countries.c.id == usa.id)))

        #Deleting with ORM does not, letting the referenced object be deleted        
        s.delete(usa)
        assertFails(IntegrityError, lambda: s.commit())

    finally:
        db_engine.echo = False
        s.close()
        metadata.drop_all(db_engine)
