
from sqlalchemy import *
from sqlalchemy.orm import *

################
# SETUP
################

engine = create_engine("mysql://GIMME A DATABASE")
engine.echo = True

metadata = MetaData(engine)
   
owner_table = Table("owner", metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String))
  
thing_table = Table("thing", metadata,
    Column("id", Integer, primary_key=True),
    Column("owner_id", Integer, ForeignKey(owner_table.c.id)),
    Column("name", String))

try:
    owner_table.create()
    thing_table.create()

    owner_table.insert().execute([
        {"id": 1, "name": "Jorge"},
        {"id": 2, "name": "Martin"}
    ])

    thing_table.insert().execute([
        {"id": 1,  "owner_id": 1, "name": "Chair"},
        {"id": 2,  "owner_id": 1, "name": "Dog"},
        {"id": 3,  "owner_id": 1, "name": "Mountain"},
        {"id": 4,  "owner_id": 1, "name": "Item"},
        {"id": 5,  "owner_id": 1, "name": "Sword"},
        {"id": 6,  "owner_id": 2, "name": "Razor"},
        {"id": 7,  "owner_id": 2, "name": "Laptop"},
        {"id": 8,  "owner_id": 2, "name": "Something"},
        {"id": 9,  "owner_id": 2, "name": "Data"},
        {"id": 10,  "owner_id": 2, "name": "More Data"},
    ])
except:
    pass

class Owner(object): pass
class Thing(object): 
    def __repr__(self):
        return "<Thing %s owned by %s>" % (self.name, self.owner.name)

mapper(Owner, owner_table)
mapper(Thing, thing_table, properties=dict(
    owner_id = deferred(thing_table.c.owner_id),
    owner = relation(Owner, uselist=False)
))

session = create_session(engine)

################
# TEST
################

# This will work, owner_id is no longer deferred
print session.query(Thing).options(undefer("owner_id"), eagerload("owner")).limit(1).get(1)

session.clear()

# Hah!
print session.query(Thing).options(eagerload("owner")).limit(1).get(1)


