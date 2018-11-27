from sqlalchemy import *

# The setup here is identical to the example at:
# http://sqlalchemy.org/docs/adv_datamapping.myt#advdatamapping_inheritance_multiple
# except for the foreign key to managers on engineers.

url = 'sqlite:///:memory:'
engine = create_engine(url)
metadata = BoundMetaData(engine)
session = create_session(bind_to=engine)

people = Table('people', metadata, 
   Column('person_id', Integer, primary_key=True),
   Column('name', String(50)),
   Column('type', String(30)),
)

managers = Table('managers', metadata, 
   Column('person_id', Integer, ForeignKey('people.person_id'), primary_key=True),
   Column('manager_data', String(50)),
)

engineers = Table('engineers', metadata, 
   Column('person_id', Integer, ForeignKey('people.person_id'), primary_key=True),
   Column('engineer_info', String(50)),
   Column('manager_id',Integer,ForeignKey('managers.person_id')),
)

metadata.create_all()

class Person(object):
    pass
class Engineer(Person):
    pass
class Manager(Person):
    pass

person_mapper = mapper(Person, people)
mapper(Engineer, engineers, inherits=person_mapper)
mapper(Manager, managers, inherits=person_mapper,properties=dict(
    minions=relation(Engineer),
))


#######################################

engine.echo=True
session.echo_uow=True

# This works...
eng = Engineer()
mgr = Manager()
#mgr.minions.append(eng)
session.save(eng)
session.save(mgr)
session.flush()

# This does not
eng = Engineer()
mgr = Manager()
mgr.minions.append(eng)
session.save(eng)
session.save(mgr)
session.flush()
