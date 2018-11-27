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

class Company(object):
    pass

class Employee(object):
    def __init__(self, name):
        self.name = name
    def __repr__(self):
        return self.__class__.__name__ + " " + self.name

mapper(Company, companies, properties={
       'employees': relation(Employee, backref='company')
       })


mapper(Employee, employees, polymorphic_on=employees.c.type,
        polymorphic_identity='employee')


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
    print '*** QUERY: list(session.query(Employee, Employee.name)) -> OK'
    l = list(session.query(Employee, Employee.name))
    print '*** RESULT:', l
    
    print '*** QUERY: list(session.query(Employee, Employee.company)) -> UNEXPECTEDLY RETURNS 5-ELEMENT TUPLES'
    l = list(session.query(Employee, Employee.company))
    print '*** RESULT:', l

    assert len(l) == 3
    for e in l:
        assert len(e) == 2
        assert e[0].company is e[1]

