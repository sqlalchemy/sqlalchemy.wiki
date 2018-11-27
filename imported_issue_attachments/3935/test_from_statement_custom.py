from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.dialects.postgresql import ARRAY
import sqlalchemy.types as types

Base = declarative_base()

class Obj(object):
    def __init__(self, s):
        self.s = s

    def __str__(self):
        return str(self.s)

class ObjType(types.TypeDecorator):
    impl = types.Unicode

    def process_bind_param(self, value, engine):
        """Convert a Obj object into a formatted string"""
        return str(value)

    def process_result_value(self, value, engine):
        """Convert a formatted string into a Obj object"""
        r = Obj(value)
        return r


class Test(Base):
    __tablename__ = 'test_custom'

    id = Column(Integer, primary_key=True)
    custom_string = Column(ObjType)

#e = create_engine("postgresql://scott:tiger@localhost/test", echo=True)
e = create_engine("postgresql://postgres@localhost:5465/test", echo=True)
Base.metadata.create_all(e)

s = Session(e)
t1 = s.query(Test).get(1)
if not t1:
    t1 = Test(custom_string='x')
    s.add(t1)
s.commit()

assert isinstance(s.query(Test.custom_string).first()[0], Obj)  # grand
assert isinstance(s.query(Test.custom_string).from_statement(text('select id, custom_string from test_custom limit 1')).first()[0], Obj)  # oops, string
