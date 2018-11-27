from sqlalchemy import create_engine, Column, Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

engine = create_engine('mssql://username:password@SQL2005/db')
engine.echo = True
Base = declarative_base(engine)

class ActivityHistory(Base):
    __tablename__ = "TABLENAME"
    __table_args__ = ({"autoload":True})
    id = Column(Integer, primary_key=True)
    
Session = sessionmaker(bind=engine)
session = Session()
