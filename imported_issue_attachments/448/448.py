from sqlalchemy import *
from sqlalchemy.ext.selectresults import SelectResults

metadata = BoundMetaData('sqlite://')

#  cars---owned by---  people (abstract) --- has a --- status
#   |                  ^    ^                            |
#   |                  |    |                            |
#   |          engineers    managers                     |
#   |                                                    |
#   +--------------------------------------- has a ------+

# table definitions
status = Table('status', metadata, 
   Column('status_id', Integer, primary_key=True),
   Column('name', String(20)))

people = Table('people', metadata, 
   Column('person_id', Integer, primary_key=True),
   Column('status_id', Integer, ForeignKey('status.status_id'), nullable=False),
   Column('name', String(50)))

engineers = Table('engineers', metadata, 
   Column('person_id', Integer, ForeignKey('people.person_id'), primary_key=True),
   Column('field', String(30)))
   
managers = Table('managers', metadata, 
   Column('person_id', Integer, ForeignKey('people.person_id'), primary_key=True),
   Column('category', String(70)))

cars = Table('cars', metadata, 
   Column('car_id', Integer, primary_key=True),
   Column('status_id', Integer, ForeignKey('status.status_id'), nullable=False),
   Column('owner', Integer, ForeignKey('people.person_id'), nullable=False))

# class definitions
class PersistentObject(object):
    def __init__(self, **kwargs):
        for key, value in kwargs.iteritems():
            setattr(self, key, value)
class Status(PersistentObject):
    def __repr__(self):
        return "Status %s" % self.name
class Person(PersistentObject):
    def __repr__(self):
        return "Ordinary person %s" % self.name
class Engineer(Person):
    def __repr__(self):
        return "Engineer %s, field %s, status %s" % (self.name, self.field, self.status)
class Manager(Person):
    def __repr__(self):
        return "Manager %s, category %s, status %s" % (self.name, self.category, self.status)
class Car(PersistentObject):
    def __repr__(self):
        return "Car number %d" % self.car_id

# create a union that represents both types of joins.  
employee_join = polymorphic_union(
    {
        'engineer':people.join(engineers),
        'manager':people.join(managers),
    }, "type", 'employee_join')

status_mapper   = mapper(Status, status)
person_mapper   = mapper(Person, people, select_table=employee_join,polymorphic_on=employee_join.c.type, polymorphic_identity='person', properties={'status':relation(status_mapper)})
engineer_mapper = mapper(Engineer, engineers, inherits=person_mapper, polymorphic_identity='engineer')
manager_mapper  = mapper(Manager, managers, inherits=person_mapper, polymorphic_identity='manager')
car_mapper      = mapper(Car, cars, properties= {'employee':relation(person_mapper), 'status':relation(status_mapper)})

metadata.create_all()
session = create_session(echo_uow=False)

active = Status(name="active")
dead = Status(name="dead")

session.save(active)
session.save(dead)
session.flush()

# creating 5 managers named from M1 to M5 and 5 engineers named from E1 to E5
# M4, M5, E4 and E5 are dead
for i in range(1,5):
    if i<4:
        status=active
    else:
        status=dead
    session.save(Manager(name="M%d" % i,category="YYYYYYYYY",status=status))
    session.save(Engineer(name="E%d" % i,field="X",status=status))

session.flush()
# get E4
engineer4 = session.query(engineer_mapper).get_by(name="E4")

# create 2 cars for E4, one active and one dead
car1 = Car(employee=engineer4,status=active)
car2 = Car(employee=engineer4,status=dead)
session.save(car1)
session.save(car2)
session.flush()
session.clear()

metadata.engine.echo = True

#for activeCars in SelectResults(session.query(Car)).join_to('status').select(status.c.name=="active"):
#    print activeCars
#for activePerson in  SelectResults(session.query(Person)).join_to('status').select(status.c.name=="active"):
#    print activePerson
for activeEngineer in  SelectResults(session.query(Engineer)).join_to('status').select(status.c.name=="active"):
    print activeEngineer

metadata.engine.echo = False
metadata.drop_all()
