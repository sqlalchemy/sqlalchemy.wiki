#!/usr/bin/env python
# encoding: utf-8
"""
"""

import sys
import os
from sqlalchemy import Table, Column, Integer, String, MetaData, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import logging

logging.basicConfig()
logging.getLogger('sqlalchemy.engine').setLevel(logging.DEBUG)
logging.getLogger('sqlalchemy.orm.unitofwork').setLevel(logging.DEBUG)
import Config

Base = declarative_base()

class Usertest(Base):
    __tablename__ = 'userstest'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(25))
    fullname = Column(String(25))
    password = Column(String)
    
    def __init__(self, name, fullname, password):
        self.name = name
        self.fullname = fullname
        self.password = password
    
    def __repr__(self):
        return "<Usertest('%s','%s', '%s')>" % (self.name, self.fullname, self.password)
    


def main():
    engine = create_engine('mysql+zxjdbc://'+Config.db_username+':'+Config.db_password+'@'+Config.db_host+'/'+Config.db_database, echo=False)
    Base.metadata.create_all(engine) 
    Session = sessionmaker()
    Session.configure(bind=engine)
    session = Session()
    ed_user = Usertest('ed', 'Ed Jones', 'edspassword')
    session.add(ed_user)
    session.commit()
    for instance in session.query(Usertest).all():
        print instance.name, instance.id

if __name__ == '__main__':
    main()

