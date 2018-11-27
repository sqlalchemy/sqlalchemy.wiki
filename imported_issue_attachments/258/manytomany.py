#!/usr/bin/python

from sqlalchemy import *

session = create_session()
db_engine = create_engine("postgres://mage:xxx@127.0.0.1:5432/alch")

meta = BoundMetaData(db_engine)

table_languages = Table('languages', meta,
    Column('id', Integer, primary_key=True),
    Column('iso_code', String(2)),
    Column('language', String(100)))

table_invasives = Table('invasives', meta,
    Column('id', Integer, primary_key=True),
    Column('foobar', String(50)))

table_invasive_names = Table('invasive_names', meta,
    Column('invasive_id', Integer, ForeignKey('invasives.id'), primary_key=True, nullable=False),
    Column('language_id', Integer, ForeignKey('languages.id'), primary_key=True, nullable=False),
    Column('name', String(50), nullable=False))

class Language(object):
    pass

class Invasive(object):
    pass

class InvasiveName(object):
    pass

mapper(InvasiveName, table_invasive_names)

mapper(Language, table_languages, properties = {
        'names' : relation(InvasiveName, backref='language', cascade='all, delete-orphan')
    }
)

mapper(Invasive, table_invasives, properties = {
        'names' : relation(InvasiveName, backref='invasive', cascade='all, delete-orphan')
    }
)

query_invasive_name = session.query(InvasiveName)
query_invasive = session.query(Invasive)
query_language = session.query(Language)

species = query_invasive.get(3)
lang_english = query_language.get_by_iso_code('en')
new_name = InvasiveName()
new_name.name='species 3 english NEW NAME'
new_name.language=lang_english
session.save(new_name)
species.names = []
species.names.append(new_name)
session.flush()

