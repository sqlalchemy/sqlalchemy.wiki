#!/usr/bin/env python

import sqlalchemy as sa
from sqlalchemy import Integer, String, ForeignKey, MetaData,\
                       and_, Table, Column, engine_from_config
from sqlalchemy.orm import mapper, relationship, relation, \
                    backref, create_session, configure_mappers, \
                    clear_mappers, sessionmaker, attributes,\
                    Session, composite, column_property, \
                    scoped_session, joinedload, aliased

metadata=MetaData()

company_t = Table('company_t', metadata,
      Column('company_id', Integer, primary_key=True),
      Column('name', sa.Unicode(30)))

employee_t = Table('employee_t', metadata,
      Column('company_id', Integer, primary_key=True),
      Column('emp_id', Integer, primary_key=True),
      Column('name', sa.Unicode(30)),
      Column('reports_to_id', Integer),
      sa.ForeignKeyConstraint(
          ['company_id'],
          ['company_t.company_id']),
      sa.ForeignKeyConstraint(
          ['company_id', 'reports_to_id'],
          ['employee_t.company_id', 'employee_t.emp_id']))

class Company(object):
    pass

class Employee(object):
    def __init__(self, name, company, emp_id, reports_to=None):
        self.name = name
        self.company = company
        self.emp_id = emp_id
        self.reports_to = reports_to

mapper(Company, company_t)
mapper(Employee, employee_t, properties= {
    'company' : relationship(Company, backref='employees'),
    'reports_to' : relationship(Employee,
        _local_remote_pairs = [
            (employee_t.c.reports_to_id, employee_t.c.emp_id),
                (employee_t.c.company_id, employee_t.c.company_id)
        ],
        foreign_keys=[employee_t.c.reports_to_id],
        backref=backref('employees', foreign_keys=None)
        )
})

c1 = Company()
c2 = Company()

e1 = Employee(u'emp1', c1, 1)
e2 = Employee(u'emp2', c1, 2, e1)
e3 = Employee(u'emp3', c1, 3, e1)
e4 = Employee(u'emp4', c1, 4, e3)
e5 = Employee(u'emp5', c2, 1)
e6 = Employee(u'emp6', c2, 2, e5)
e7 = Employee(u'emp7', c2, 3, e5)

engine = engine_from_config({
    "sqlalchemy.url"  : "sqlite:///memory",
    "sqlalchemy.echo"  : False,
})
sess = scoped_session(sessionmaker(bind=engine))()

metadata.bind=engine
metadata.create_all()

sess.add_all((c1, c2))
sess.flush()
sess.expunge_all()

print "---SQL for: sess.query(Employee).outerjoin(Employee, Employee.reports_to)\n"
print str(sess.query(Employee).outerjoin(Employee, Employee.reports_to))

print "\n\n---SQL for: sess.query(Employee).outerjoin(Employee, Employee.reports_to, aliased=True)\n"
print str(sess.query(Employee).outerjoin(Employee, Employee.reports_to, aliased=True))
print "\n\n---SQL for: Boss = aliased(Employee); sess.query(Employee).outerjoin(Boss, (Employee.reports_to_id == Boss.emp_id) & (Employee.company_id == Boss.company_id))\n"
Boss = aliased(Employee)
print str(sess.query(Employee).outerjoin(Boss, (Employee.reports_to_id == Boss.emp_id) & (Employee.company_id == Boss.company_id)))

