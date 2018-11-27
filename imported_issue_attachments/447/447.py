from sqlalchemy import *

metadata = BoundMetaData('sqlite://')

#          people (abstract) ---may have---* cars ---may have---* accidents
#          ^    ^
#          |    |
#  engineers    managers

# table definitions
people = Table('people', metadata, 
   Column('person_id', Integer, primary_key=True),
   Column('name', String(50)))

engineers = Table('engineers', metadata, 
   Column('person_id', Integer, ForeignKey('people.person_id'), primary_key=True),
   Column('field', String(30)))
   
managers = Table('managers', metadata, 
   Column('person_id', Integer, ForeignKey('people.person_id'), primary_key=True),
   Column('category', String(70)))

cars = Table('cars', metadata, 
   Column('car_id', Integer, primary_key=True),
   Column('owner', Integer, ForeignKey('people.person_id'), nullable=False))

accidents = Table('accidents', metadata, 
   Column('accident_id', Integer, primary_key=True),
   Column('car_id', Integer, ForeignKey('cars.car_id'), nullable=False),
   Column('date', Date, nullable=False))

# class definitions
class PersistentObject(object):
    def __init__(self, **kwargs):
        for key, value in kwargs.iteritems():
            setattr(self, key, value)
class Person(PersistentObject):
    def __repr__(self):
        return "Ordinary person %s" % self.name
class Engineer(Person):
    def __repr__(self):
        return "Engineer %s, field %s" % (self.name, self.field)
class Manager(Person):
    def __repr__(self):
        return "Manager %s, category %s" % (self.name, self.category)
class Car(PersistentObject):
    def __repr__(self):
        return "Car number %d" % self.car_id
class Accident(PersistentObject):
    def __repr__(self):
        return "Accident number %d" % self.accident_id

# create a union that represents both types of joins.  
employee_join = polymorphic_union(
    {
        'engineer':people.join(engineers),
        'manager':people.join(managers),
    }, "type", 'employee_join')

person_mapper   = mapper(Person, people, select_table=employee_join,polymorphic_on=employee_join.c.type, polymorphic_identity='person')
engineer_mapper = mapper(Engineer, engineers, inherits=person_mapper, polymorphic_identity='engineer')
manager_mapper  = mapper(Manager, managers, inherits=person_mapper, polymorphic_identity='manager')
car_mapper      = mapper(Car, cars, properties= {'employee':relation(person_mapper, backref='cars')})
accident_mapper = mapper(Accident, accidents, properties= {'car':relation(car_mapper, backref='accidents')})

metadata.create_all()
session = create_session(echo_uow=False)

# creating 5 managers named from M1 to M5 and 5 engineers named from E1 to E5
for i in range(1,5):
    session.save(Manager(name="M%d" % i,category="YYYYYYYYY"))
    session.save(Engineer(name="E%d" % i,field="X"))

session.flush()

# get E4
engineer4 = session.query(engineer_mapper).get_by(name="E4")

# create 2 cars for E4, one active and one dead
car1 = Car(employee=engineer4)
car2 = Car(employee=engineer4)
session.save(car1)
session.save(car2)

session.save(Accident(car=car1,date='2006-01-06'))
session.save(Accident(car=car1,date='2007-01-07'))
session.save(Accident(car=car2,date='2006-12-31'))

session.flush()
session.clear()

engineer4 = session.query(engineer_mapper).get_by(name="E4")

print "\n\n"
metadata.engine.echo = True

# Retreive all accidents caused by engineer E4

# This will retrieve the cars (one select)  and then the accidents (one select for every cars = two selects), total: 3 selects
for car in engineer4.cars:
    for accident in car.accidents:
        print accident

# If property "cars" is an object with more intelligence than a simple list (something like SelectResults ?), but still "iterable" it should be very interesting to do in one select:
for accident in engineer4.cars.accidents:
    print accident

metadata.engine.echo = False
metadata.drop_all()
