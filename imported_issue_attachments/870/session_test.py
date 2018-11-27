
from sqlalchemy import *
from sqlalchemy.orm import *

################
# SETUP
################

engine = create_engine("sqlite:///:memory:")

metadata = MetaData(engine)
   
thing_table = Table("thing", metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String))
    
human_table = Table("human", metadata,
    Column("id", Integer, primary_key=True),
    Column("thing_id", Integer, ForeignKey(thing_table.c.id)),
    Column("name", String))

human_table.create()
thing_table.create()

thing_table.insert().execute([
    {"id": 1, "name": "Chair"},
])

human_table.insert().execute([
    {"id": 1, "thing_id": 1, "name": "Clark Kent"},
])

class Human(object): pass
class Thing(object): pass
    
mapper(Human, human_table, properties={"thing": relation(Thing)})
mapper(Thing, thing_table, properties={"name": deferred(thing_table.c.name)})

session = create_session(engine)

################
# TEST
################

def test(str, thing):
    if "name" in thing._state.dict:
        print str, "passed"
    else:
        print str, "failed"


thing = session.query(Thing).options(undefer("name")).first()
test("No previous query:", thing)

session.clear()

################

result = session.query(Thing).first()
session.clear()
thing = session.query(Thing).options(undefer("name")).first()
test("Load same query twice, session clear:", thing)

session.clear()

################

human = session.query(Human).options(eagerload("thing")).first()
session.clear()
thing = session.query(Thing).options(undefer("name")).first()
test("Eagerload with session clear:", thing)

session.clear()

################

result = session.query(Human).add_entity(Thing).join("thing").first()
session.clear()
thing = session.query(Thing).options(undefer("name")).first()
test("Join with session clear:", thing)

session.clear()

################

result = session.query(Thing).first()
thing = session.query(Thing).options(undefer("name")).first()
test("Load same query twice, without session clear:", thing)

session.clear()

################

human = session.query(Human).options(eagerload("thing")).first()
thing = session.query(Thing).options(undefer("name")).first()
test("Eagerload without session clear:", thing)

session.clear()

################

result = session.query(Human).add_entity(Thing).join("thing").first()
thing = session.query(Thing).options(undefer("name")).first()
test("Join without session clear:", thing)

session.clear()



