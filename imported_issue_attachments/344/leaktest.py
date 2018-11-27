import gc
import sys
from sqlalchemy import *

# Basic example database
engine = create_engine('sqlite://')
metadata = BoundMetaData(engine)
company_table = Table('company', metadata,
                      Column('id', Integer, primary_key=True),
                      Column('name', String))

person_table = Table('person', metadata,
                     Column('id', Integer, primary_key=True),
                     Column('name', String),
                     Column('company_id', Integer, ForeignKey('company.id')))
metadata.create_all()


# Classes mapping to the above tables
class Person(object):
    pass
mapper(Person, person_table)

class Company(object):
    pass
mapper(Company, company_table,
       properties={'people': relation(Person, backref='company')})


# Print out some stats about objects in memory
def dump_objects(session, title):
    print title
    print '=' * len(title)
    objects = gc.get_objects()
    print "%d objects in total" % len(objects)
    print "%d objects in identity map" % len(session.identity_map)

    tasks = [obj for obj in objects if isinstance(obj, orm.unitofwork.UOWTask)]
    print "%d task objects" % (len(tasks))
    print ""

    
def test():
    session = create_session(bind_to=engine)

    dump_objects(session, 'Start')

    # Create five companies
    companies = []
    for i in range(5):
        company = Company()
        company.name = 'Company %d' % i
        session.save(company)
        companies.append(company)
    del company

    # Create 100 people shared between the companies
    for i in range(100):
        person = Person()
        person.name = 'Person %d' % i
        person.company = companies[i%5]
        session.save(person)
        session.flush()

    del person
    del companies
    
    dump_objects(session, 'Before clear')

    session.clear()

    dump_objects(session, 'After clear')


if __name__ == '__main__':
    test()
