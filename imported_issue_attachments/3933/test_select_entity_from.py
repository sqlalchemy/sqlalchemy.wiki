from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.dialects.postgresql import ARRAY

Base = declarative_base()


class Test (Base):
    __tablename__ = 'test'

    id = Column(Integer, primary_key=True)
    pay = Column(Integer)

#e = create_engine("postgresql://scott:tiger@localhost/test", echo=True)
e = create_engine("postgresql://postgres@localhost:5465/test", echo=True)
Base.metadata.create_all(e)

s = Session(e)
t1 = s.query(Test).get(1)
if not t1:
    t1 = Test(pay=100)
    s.add(t1)
s.execute('CREATE OR REPLACE VIEW test_view AS SELECT id, pay*2 as pay FROM test;')
s.commit()
v = Table('test_view', Base.metadata, autoload=True, autoload_with=e)
print s.query(Test.pay).select_entity_from(aliased(Test, alias=v, adapt_on_names=True)).first()[0]
assert 100 == s.query(Test.pay).select_entity_from(select([aliased(Test)])).first()[0]  # good
assert 200 == s.query(Test.pay).select_entity_from(select([aliased(Test, alias=v)])).first()[0]  # bad
assert 200 == s.query(Test.pay).select_entity_from(select([aliased(Test, alias=v, adapt_on_names=True)])).first()[0]  # bad
