from sqlalchemy import *

metadata = BoundMetaData('sqlite://')

#  cars---owned by---  people (abstract)
#                      ^    ^
#                      |    |
#              engineers    managers

# table definitions
people = Table('people', metadata, 
   Column('person_id', Integer, primary_key=True),
   Column('name', String(50)))

engineers = Table('engineers', metadata, 
   Column('person_id', Integer, ForeignKey('people.person_id'), primary_key=True),
   Column('status', String(30)))
   
managers = Table('managers', metadata, 
   Column('person_id', Integer, ForeignKey('people.person_id'), primary_key=True),
   Column('longer_status', String(70)))

cars = Table('cars', metadata, 
   Column('car_id', Integer, primary_key=True),
   Column('owner', Integer, ForeignKey('people.person_id')))

# class definitions
class Person(object):
    def __init__(self, **kwargs):
        for key, value in kwargs.iteritems():
            setattr(self, key, value)
    def __repr__(self):
        return "Ordinary person %s" % self.name
class Engineer(Person):
    def __repr__(self):
        return "Engineer %s, status %s" % (self.name, self.status)
class Manager(Person):
    def __repr__(self):
        return "Manager %s, status %s" % (self.name, self.longer_status)
class Car(object):
    def __init__(self, **kwargs):
        for key, value in kwargs.iteritems():
            setattr(self, key, value)
    def __repr__(self):
        return "Car number %d" % self.car_id

# create a union that represents both types of joins.  
employee_join = polymorphic_union(
    {
        'engineer':people.join(engineers),
        'manager':people.join(managers),
    }, "type", 'employee_join')

person_mapper   = mapper(Person, people, select_table=employee_join,polymorphic_on=employee_join.c.type, polymorphic_identity='person')
engineer_mapper = mapper(Engineer, engineers, inherits=person_mapper, polymorphic_identity='engineer')
manager_mapper  = mapper(Manager, managers, inherits=person_mapper, polymorphic_identity='manager')
car_mapper      = mapper(Car, cars, properties= {'employee':relation(person_mapper)})
#car_mapper      = mapper(Car, cars, properties= {'employee':relation(person_mapper,primaryjoin=cars.c.owner==employee_join.c.person_id)})
#car_mapper      = mapper(Car, cars, properties= {'employee':relation(person_mapper,primaryjoin=cars.c.owner==people.c.person_id)})

metadata.create_all()
session = create_session(echo_uow=False)

# creating 5 managers named from M1 to E5
for i in range(1,5):
    session.save(Manager(name="M%d" % i,longer_status="YYYYYYYYY"))
# creating 5 engineers named from E1 to E5
for i in range(1,5):
    session.save(Engineer(name="E%d" % i,status="X"))

session.flush()

engineer4 = session.query(Engineer).selectfirst_by(name="E4")

car1 = Car(owner=engineer4.person_id)
session.save(car1)
session.flush()

metadata.engine.echo = True

usingGet = session.query(person_mapper).get(car1.owner)
usingProperty = car1.employee

print "\n\n\n"

# All print should output the same person (engineer E4)
print "-----> engineer4: ", engineer4
print "-----> session.query(person_mapper).get(car1.owner): ", usingGet
print "-----> car1.employee: ", usingProperty, " Oops!" # Here is the error

metadata.engine.echo = False

metadata.drop_all()
