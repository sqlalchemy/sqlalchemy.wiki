from sqlalchemy import MetaData, Table, Column, Integer, String, ForeignKey, create_engine
from sqlalchemy.orm import mapper, relationship, sessionmaker, column_property

metadata = MetaData()

person_table = Table('person', metadata,
    Column('name', String(10), primary_key=True),
)

task_table = Table('task', metadata,
    Column('id', String(3), primary_key=True),
    Column('type', String(10)),
    Column('person_name', ForeignKey("person.name"))
)

serve_beer_table = Table('task_serve_beer', metadata,
    Column('task_id', String(3), ForeignKey('task.id'), primary_key=True),
    Column('person_name', String(10), ForeignKey('person.name')),
    Column('beer', String(50))
)

give_check_table = Table('task_give_check', metadata,
    Column('task_id', String(3), ForeignKey('task.id'), primary_key=True),
    Column('person_name', String(10), ForeignKey('person.name')),
    Column('amount', Integer)
)

def name_or_none(person):
    if person is None:
        return None
    else:
        return person.name

class Person():
    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)

class Task():
    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)

class ServeBeer(Task):
    pass

class GiveCheck(Task):
    pass

mapper(Person, person_table)


task_mapper = mapper(Task, task_table, polymorphic_on=task_table.c.type,
    polymorphic_identity='meta',
    properties={
        'initiator' : relationship(Person)
    }
)

# docs say inherits property should point to base class
mapper(ServeBeer, serve_beer_table, inherits=Task,
    polymorphic_identity='beer',
    properties={
        'servant' : relationship(Person),
        'beer': column_property(serve_beer_table.c.beer)
    }
)

# and example say it should point to it's mapper
mapper(GiveCheck, give_check_table, inherits=task_mapper,
    polymorphic_identity='check',
    properties={
        'customer' : relationship(Person),
        'amount': column_property(give_check_table.c.amount)
    }
)

engine = create_engine('sqlite://', echo=True)
metadata.create_all(engine)
session = sessionmaker(engine)()

boss = Person(name='a Boss')
peon = Person(name='a peon')
drunk = Person(name='a drunk')
session.add_all((boss, peon, drunk))
foo = ServeBeer(id="foo", initiator=boss, beer="Koestritzer")
baz = GiveCheck(id="baz", initiator=boss, amount=42)
session.add_all((foo, baz))
assert foo.servant  is None and baz.customer is None
session.commit()
assert foo.servant  is None and baz.customer is None

foo.servant = peon
baz.customer = drunk

assert foo.initiator is boss and baz.initiator is boss
session.commit()
assert foo.initiator is boss and baz.initiator is boss