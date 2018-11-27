from sqlalchemy import *
from sqlalchemy.orm import *


engine = create_engine('firebird://SYSDBA:masterkey@//home/firebird/db/test.gdb')
metadata = MetaData(bind=engine)
Session = scoped_session(sessionmaker())

class Organization(object):
    def __init__(self, id_, name):
        self.id = id_
        self.name = name

class Person(object):
    def __init__(self, id_, name):
        self.id = id_
        self.name = name

tbl_organization = Table('ORGANIZATION', metadata,
    Column('ID', Integer, primary_key=True),
    Column('NAME', String(255), nullable=False),
)

tbl_person = Table('PERSON', metadata,
    Column('ID', Integer, primary_key=True),
    Column('NAME', String(255), nullable=False),
    Column('ORGANIZATION', Integer, ForeignKey('ORGANIZATION.ID')),
)

metadata.create_all()

mapper(Organization, tbl_organization,
    properties=dict(
        id=tbl_organization.c.ID,
        name=tbl_organization.c.NAME,
        persons=dynamic_loader(Person, backref='organization',
            cascade='all, delete-orphan')
    ))

mapper(Person, tbl_person,
    properties=dict(
        id=tbl_person.c.ID,
        name=tbl_person.c.NAME
    ))

# cleanup
for obj in Session.query(Person):
    Session.delete(obj)
for obj in Session.query(Organization):
    Session.delete(obj)
Session.commit()

# fill with test data
obj = Organization(1, 'foo')
obj.persons.append(Person(1, 'bar'))
Session.save(obj)
Session.commit()

# unload everything
Session.remove()

# test
obj = Session.query(Organization).get(1)
Session.delete(obj)
Session.commit()
