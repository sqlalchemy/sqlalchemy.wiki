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

class Company(object):
    pass

class Employee(object):
    def __init__(self, name):
        self.name = name
    def __repr__(self):
        return self.__class__.__name__ + " " + self.name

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

metadata.create_all(engine)

session = Session()
if __name__ == '__main__':
    from sqlalchemy.orm import aliased

    c = aliased(Company)

    print "This works:"
    print list(session.query(c).filter(c.employees.any()))

    print
    print "This should work:"
    print list(session.query(c).filter(c.employees.of_type(Engineer).any()))

