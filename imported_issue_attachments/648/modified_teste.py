from sqlalchemy import *

db = create_engine('sqlite:////tmp/teste.sqlite')
metadata = MetaData()
metadata.connect(db)
metadata.engine.echo = True

tbl_person =    Table ( 'person', metadata,
                        Column('id', Integer, Sequence('person_seq'), primary_key = True),
                        Column('name', String(255)) )
tbl_person.create()

tbl_employee =  Table ( 'employee', metadata,
                        Column('id', Integer, ForeignKey(tbl_person.c.id), primary_key = True),
                        Column('working', Boolean, default = False) )
tbl_employee.create()



class Person(object):
    pass

class Employee(Person):
    pass


mapper_person = mapper(Person, tbl_person)
mapper_employee = mapper(Employee, tbl_employee, inherits = mapper_person)


session = create_session()

# Saving Jose Person
jose = Person()
jose.name = 'Jose'

session.save(jose)
session.flush()


# and now? How to cast Jose to an employee keeping it's ID?
try:
    # tentando uma forca bruta pelo Python...
    jose.__class__ = Employee
    jose.working = True

    # as suggested:
    # remove session idenity
    del jose._instance_key

    # remove primary key attribute
    del jose.id

    session.save(jose)

    session.flush()
except Exception, e:
    print 'Erro do primeiro teste: %s' % e     # sqlalchemy.exceptions.FlushError: Can't change the identity of instance Employee@-0x4870f7d4 in session (existing identity: (<class '__main__.Person'>, (1,), None); new identity: (<class '__main__.Employee'>, (1,), None))

try:
    # another idea?
    pass
except Exception, e:
    pass