
import sqlalchemy.types          as types
from sqlalchemy.types import TypeEngine

from sqlalchemy import Table, Column,MetaData,create_engine
from sqlalchemy.orm import mapper,sessionmaker

from deshaw.datetime.date import Date

m = MetaData()

Session=sessionmaker(autoflush         = True,
                     autocommit        = True,
                     )

class Fruit(str):
    pass

class FruitT(TypeEngine):
    def get_col_spec(self):
        return "VARCHAR(20)"

    def bind_processor(self, dialect):
        def process(value):
            return value
        return process

    def result_processor(self, dialect):
        def process(value):
            return Fruit(value)
        return process

    
t = Table('fruit', m,
          Column('fruit', FruitT, primary_key=True),
          )

class T(object):
    pass

mapper(T,t)

engine = create_engine('mssql://sa_test:sa_test@/sa_test?dsn=SA_SQL_SERVER_TEST')

m.bind=engine
engine.echo=True
m.drop_all()
m.create_all()

t.insert().execute([
    { 'fruit': 'banana'},
    ])

t.schema = 'sa_test.dbo'
session = Session()


for i in t.select().execute():
    # This outputs the correct answer:
    #     direct access to table t (single-part schema) banana <class '__main__.Fruit'>
    print 'direct access to table t (single-part schema)', i.fruit,type(i.fruit)    

for i in session.query(T):
    # This one gives the wrong type, 'str', instead of Fruit:
    #       T (multi-part schema) banana <type 'str'>
    print 'T (multi-part schema)', i.fruit,type(i.fruit)




