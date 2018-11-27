#!/usr/bin/env python

import itertools

from sqlalchemy import Table, Column, Integer, String, MetaData, ForeignKey
from sqlalchemy.orm import mapper, class_mapper
from sqlalchemy.orm import relation, backref

from sqlalchemy import create_engine
engine = create_engine('sqlite:///:memory:', echo=True)

from sqlalchemy.orm import sessionmaker
Session = sessionmaker(bind=engine)

metadata = MetaData()

companies = Table('companies', metadata,
   Column('company_id', Integer, primary_key=True),
   Column('name', String(50))
   )

employees = Table('employees', metadata,
  Column('employee_id', Integer, primary_key=True),
  Column('name', String(50)),
  Column('type', String(30), nullable=False),
  Column('company_id', Integer, ForeignKey('companies.company_id'))
)

engineers = Table('engineers', metadata,
           Column('employee_id', Integer, ForeignKey('employees.employee_id'),
               primary_key=True),
              Column('engineer_info', String(50)),
              )

managers = Table('managers', metadata,
           Column('employee_id', Integer, ForeignKey('employees.employee_id'),
               primary_key=True),
              Column('manager_data', String(50)),
              )

class Company(object):
    pass

class Employee(object):
    def __init__(self, name):
        self.name = name
    def __repr__(self):
        return self.__class__.__name__ + " " + self.name

class Manager(Employee):
    def __init__(self, name, manager_data):
        self.name = name
        self.manager_data = manager_data
    def __repr__(self):
        return self.__class__.__name__ + " " + self.name + " " +  self.manager_data

class Engineer(Employee):
    def __init__(self, name, engineer_info):
        self.name = name
        self.engineer_info = engineer_info
    def __repr__(self):
        return self.__class__.__name__ + " " + self.name + " " +  self.engineer_info

mapper(Company, companies, properties={
       'employees': relation(Employee, backref='company')
       })


mapper(Employee, employees, polymorphic_on=employees.c.type,
        polymorphic_identity='employee')
mapper(Engineer, engineers, inherits=Employee, polymorphic_identity='engineer')
mapper(Manager, managers, inherits=Employee, polymorphic_identity='manager')


metadata.create_all(engine)

session = Session()

c1 = Company()
c1.name = 'c1'
c2 = Company()
c2.name = 'c2'
e1 = Employee('e1')
e1.company = c1
e2 = Employee('e2')
e2.company = c1
e3 = Employee('e3')
e3.company = c2

session.add(c1)
session.add(c2)
session.add(e1)
session.add(e2)
session.add(e3)
session.commit()

if __name__ == '__main__':
    from sqlalchemy.orm import aliased

    e = aliased(Employee)
    c = aliased(Company)
    
    query = session.query(Employee, Company, e, c).join((Company, Employee.company)).join((c, e.company))

    assert len(list(query)) == 9  # WORKS OK

    assert query.count() == 9     # PRODUCES INCORRECT SQL

