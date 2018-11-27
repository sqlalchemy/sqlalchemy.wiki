#!/usr/bin/env python
# -*- coding: utf-8 -*-

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.schema import Column
from sqlalchemy.types import Integer, String, DateTime

from datetime import datetime

dburl = "mysql://root:@10.10.9.13/pims" # "sqlite:///:memory:" 
engine = create_engine(dburl, echo=False, pool_size=5, pool_recycle=True) 
Base = declarative_base(bind=engine)
Session = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=True) 



class GingerMtFile22(Base):
    """
    Files containing series of Ginger sending commands.
    """
    
    __tablename__ = 'ginger_mt_file22'
    __table_args__ = {'mysql_engine':'InnoDB'}
    
    #: Primary identifier of the DB record
    id = Column(Integer, primary_key=True) # base of the "sequence" counter
    
    #: Ginger Service Acronym
    ssi_acronym = Column(String(30), nullable=False)

    def __init__(self, ssi_acronym):
   
        self.ssi_acronym = ssi_acronym
        






Base.metadata.drop_all() 
Base.metadata.create_all()



session2 = Session()  # creating surrounding session BEFORE the temporary one
print session2.query(GingerMtFile22).all()

# creation with session 1
session = Session()    
a = GingerMtFile22("hello")
session.add(a)
session.commit()
session.close()

# transfer to session 2

session2.add(a)
print a.ssi_acronym

    
    