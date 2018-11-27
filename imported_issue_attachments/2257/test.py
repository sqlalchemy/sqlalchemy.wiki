from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import Column, Integer, String
from sqlalchemy.sql import or_

engine = create_engine('sqlite:///:memory:', echo = True)
base = declarative_base(bind = engine)
session = sessionmaker(bind = engine)()

class Test(base):
    __tablename__ = 'test'
    id = Column(Integer, primary_key = True)

base.metadata.create_all()


session.add_all([Test(), Test(), Test(), Test()])

disjunction = or_()

session.query(Test).filter(Test.id == 1).filter(disjunction).all()
