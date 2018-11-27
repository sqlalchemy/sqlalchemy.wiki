#!/usr/bin/python
from sqlalchemy import MetaData, Table, Column, Integer, String, ForeignKey
from sqlalchemy.orm import mapper, relationship, configure_mappers

metadata = MetaData()

people = Table('people', metadata,
                 Column('id', Integer, primary_key=True),
                 Column('type', String(30)),
                 )
users = Table ('users', metadata,
               Column('id', Integer, ForeignKey('people.id'), primary_key=True),
               Column('supervisor_id', Integer, ForeignKey('people.id')),
               )

class Person(object):
    def __init__(self, **kw):
        for key, value in kw.iteritems():
            setattr(self, key, value)

class User(Person):
    pass

mapper(Person, people,
       polymorphic_on=people.c.type,
       polymorphic_identity='person',
       )

mapper(User, users, inherits=Person,
       polymorphic_identity='user',
       inherit_condition=(users.c.id == people.c.id),
       properties = {
            'supervisor': relationship(User,
                                   primaryjoin=users.c.supervisor_id==people.c.id,
                                   remote_side=people.c.id,
                                   ),
       }
       )

configure_mappers()
