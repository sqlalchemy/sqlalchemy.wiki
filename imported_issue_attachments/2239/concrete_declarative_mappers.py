from sqlalchemy.orm.util import polymorphic_union, _mapper_or_none
from sqlalchemy.orm import mapper, attributes, configure_mappers
from sqlalchemy import event

from sqlalchemy import create_engine, Column, Integer, \
    String
from sqlalchemy.orm import Session
from sqlalchemy.ext.declarative import declarative_base, declared_attr

Base = declarative_base()


class ConcreteBase(object):
    @classmethod
    def _create_polymorphic_union(cls, mappers):
        return polymorphic_union(dict(
            (mapper.polymorphic_identity, mapper.local_table)
            for mapper in mappers
         ), 'type', 'pjoin')

    @classmethod
    def __declare_last__(cls):
        m = Employee.__mapper__
        if m.with_polymorphic:
            return
        mappers = [  sm for sm in [
                    _mapper_or_none(klass)
                    for klass in Employee.__subclasses__()
                ] if sm is not None] + [m]
        pjoin = cls._create_polymorphic_union(mappers)
        m._set_with_polymorphic(("*",pjoin))
        m._set_polymorphic_on(pjoin.c.type)

class AbstractConcreteBase(ConcreteBase):
    __abstract__ = True

    @classmethod
    def __declare_last__(cls):
        if hasattr(cls, '__mapper__'):
            return
        table = cls._create_polymorphic_union(
            m for m in [
                _mapper_or_none(klass)
                for klass in cls.__subclasses__()
            ] if m is not None
        )
        cls.__mapper__ = m = mapper(cls, table, polymorphic_on=table.c.type)
        for scls in cls.__subclasses__():
            sm = _mapper_or_none(scls)
            if sm.concrete and cls in scls.__bases__:
                sm._set_concrete_base(m)

include_base = False

if include_base:
    class Employee(ConcreteBase, Base):
        __tablename__ = 'employee'
        employee_id = Column(Integer, primary_key=True)
        name = Column(String(50))
        __mapper_args__ = {
                        'polymorphic_identity':'employee', 
                        'concrete':True}
else:
    class Employee(AbstractConcreteBase, Base):
        pass


class Manager(Employee):
    __tablename__ = 'manager'
    employee_id = Column(Integer, primary_key=True)
    name = Column(String(50))
    manager_data = Column(String(40))
    __mapper_args__ = {
                    'polymorphic_identity':'manager', 
                    'concrete':True}

class Engineer(Employee):
    __tablename__ = 'engineer'
    employee_id = Column(Integer, primary_key=True)
    name = Column(String(50))
    engineer_info = Column(String(40))
    __mapper_args__ = {'polymorphic_identity':'engineer', 
                    'concrete':True}

e = create_engine('sqlite://', echo='debug')

Base.metadata.create_all(e)

session = Session(e)

m1 = Manager(name="pointy haired boss", manager_data="manager1")
e1 = Engineer(name="wally", engineer_info="engineer1")
e2 = Engineer(name="dilbert", engineer_info="engineer2")

session.add(m1)
session.add(e1)
session.add(e2)
if include_base:
    session.add(Employee(name='e1'))
session.commit()

print session.query(Employee).all()