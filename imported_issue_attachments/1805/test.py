
from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()
Session = sessionmaker()

class Something(Base):
    __tablename__ = "something"
    prop = Column(Integer, primary_key=True)
    dprop = deferred(Column(Integer))

print repr(Something.prop) # InstrumentedAttribute
print repr(Something.dprop) # InstrumentedAttribute

class SomethingMixin(object):
    prop = Column(Integer, primary_key=True)
    dprop = deferred(Column(Integer))

class Something2(Base, SomethingMixin):
    __tablename__ = "whocares"

print repr(Something2.prop) # InstrumentedAttribute
print repr(Something2.dprop) # ColumnProperty
