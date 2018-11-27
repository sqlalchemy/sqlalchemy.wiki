import logging
import os

from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import create_engine
from sqlalchemy import Column, Enum

user_pass = ('sysdba', 'masterkey')
engine = create_engine('firebird://%s:%s@localhost//tmp/test.fdb' % user_pass)
Base = declarative_base()
E = Enum(("x",))

class A(Base):
  __tablename__ = 'a'
  c = Column(E, primary_key=True)

create_statement = (
    '''echo create database "'127.0.0.1:/tmp/test.fdb'" ''' +
    '''user "'%s'" password "'%s'" ";" | isql-fb''') % user_pass
os.system(create_statement)

logging.basicConfig(filename="ddl.log")
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)
A.__table__.create(bind=engine)
