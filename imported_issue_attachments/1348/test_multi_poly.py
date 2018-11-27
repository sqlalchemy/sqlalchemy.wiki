from sqlalchemy.orm import mapper, backref, relation
from sqlalchemy import Table, Column, MetaData, ForeignKey
from sqlalchemy.databases.postgres import PGString as String, PGText as Text, PGInteger as Integer

metadata = MetaData()
tools_table = Table('tools', metadata, 
                    Column('toolID', Integer, primary_key=True),
                    Column('name', Text(convert_unicode=False, assert_unicode=None), nullable=False),
                    )

samples_table = Table('samples',  metadata, 
                                     Column('sampleID', String(convert_unicode=True, length=20), primary_key=True, nullable=False),
                                     Column('name', Text(convert_unicode=False, assert_unicode=None), nullable=False),
                                     )


notes_table = Table('notes', metadata,
                        Column('noteID', Integer, primary_key=True),
                        Column('assocID', String(length=120)),
                        Column('assocType', String(length=60)),
                        Column('comments', Text, nullable=False),
                        )

class DBObject(object):
    """DBObject Class
    """
    
    def __init__(self, **kw):
        """(**kw)->DBObject
        
        This allows for classes to be initialized with their properties.
        """
        for key, value in kw.iteritems():
            #print key, value
            setattr(self, key, value)

    @property
    def __json__(self):
        d = {}
        for prop in self.__dict__:
            if not prop.startswith('_'):
                d[prop] = getattr(self, prop)
        return d

class Note(DBObject):pass
class Sample(DBObject):pass
class Tool(DBObject):pass

mapper(Note, notes_table)
mapper(Tool, tools_table)
mapper(Sample, samples_table)

from sqlalchemy.orm import class_mapper
from sqlalchemy import and_, cast

def notable(cls, name='notes', uselist=True):
    """noteable 'interface'."""

    mapper = class_mapper(cls)
    table = mapper.local_table
    primary_key =  list(table.primary_key)[0]

    # no constraints.  therefore define constraints in an ad-hoc fashion.
    primaryjoin = and_(
            notes_table.c.assocID == cast(primary_key, String(120)),
            notes_table.c.assocType == table.name
    )

    foreign_keys = [primary_key]

    mapper.add_property('_'+name, relation(
            Note,
            primaryjoin=primaryjoin, uselist=uselist, foreign_keys=foreign_keys,
            viewonly=True,
#            remote_side='assocID'
        ))
    
    def getter(self):
        return getattr(self, '_'+name)

    def setter(self, items):
        for item in items:
            item.assocID = str(getattr(self, primary_key.key))
            item.assocType = table.name
        setattr(self, '_'+name, items)

    new_prop = property(getter, setter)
    setattr(cls, name, new_prop)

notable(Sample)
notable(Tool)

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


engine = create_engine("postgres://pdilops@localhost/TestSamples")
metadata.bind = engine
metadata.drop_all()
metadata.create_all()

session = sessionmaker(bind=engine)()

sample = Sample(sampleID='sample1', name='sample_name')
session.add(sample)

note = Note(comments='notes')
session.add(note)
session.flush()

sample.notes = [note,]
session.flush()

print note.__json__

tool = Tool(name='tool1')
session.add(tool)

note = Note(comments='notes')
session.add(note)
session.flush()

tool.notes = [note,]
session.flush()

print note.__json__
