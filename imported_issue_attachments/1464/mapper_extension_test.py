from sqlalchemy import MetaData, Table, Sequence,Index,PrimaryKeyConstraint, Column, types, create_engine
from sqlalchemy.orm import mapper,class_mapper, properties,interfaces
import sqlalchemy.orm
from sqlalchemy.orm.interfaces import MapperExtension,EXT_CONTINUE
from sqlalchemy.orm import mapper, sessionmaker, attributes


print sys.modules['sqlalchemy.orm']

class DummyInstrumentation(interfaces.InstrumentationManager):
    pass

sqlalchemy.orm.attributes.instrumentation_finders.append(
    lambda cls: DummyInstrumentation)


e = create_engine('sqlite:///:memory:')
m = MetaData(bind=e)

mpv1 = Table('mpv1', m,
             Column('md5id', types.Integer(), nullable=False,autoincrement=False,primary_key=True),
             Column('scenario', types.Integer(), nullable=False,autoincrement=False,primary_key=True),
             Column('value', types.Float(), nullable=False),
             )

mpv2 = Table('mpv2', m,
             Column('md5id', types.Integer(), nullable=False,autoincrement=False,primary_key=True),
             Column('scenario', types.Integer(), nullable=False,autoincrement=False,primary_key=True),
             Column('value', types.Float(), nullable=False),
             )

m.create_all()

class DummyMapperExtension(MapperExtension):
    pass

class ModelPresentValue1(object):
   pass

class ModelPresentValue2(object):
   pass

mapper(ModelPresentValue1, mpv1)
mapper(ModelPresentValue2, mpv2, extension=DummyMapperExtension())

Session = sessionmaker(bind=e)
session = Session()

tmp = [
    { 'md5id': 32, 'scenario': 100, 'value': 21. },
    { 'md5id': 57, 'scenario': 200, 'value': -3. },
    ]

for i in tmp:
    o = ModelPresentValue1()
    o.md5id    = i['md5id']
    o.scenario = i['scenario']
    o.value    = i['value']
    session.merge(o)

    o = ModelPresentValue2()
    o.md5id    = i['md5id']
    o.scenario = i['scenario']
    o.value    = i['value']
    session.merge(o)

    o = ModelPresentValue1()
    o.md5id    = i['md5id']
    o.scenario = i['scenario']
    o.value    = i['value']
    session.merge(o)

    o = ModelPresentValue2()
    o.md5id    = i['md5id']
    o.scenario = i['scenario']
    o.value    = i['value']
    session.merge(o)    

