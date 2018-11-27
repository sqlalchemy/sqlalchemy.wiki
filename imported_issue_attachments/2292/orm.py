'''
Created on 2011-10-7

@author: lize
'''

from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column,String,Integer 
from sqlalchemy.orm import relationship
from sqlalchemy.schema import ForeignKey
from sqlalchemy.types import CHAR
from sqlalchemy.engine import create_engine
from sqlalchemy.orm.session import sessionmaker

Base=declarative_base()

class User(Base):
    '''
    user class
    '''
    __tablename__='user'
    id=Column(Integer,primary_key=True) #@ReservedAssignment
    username=Column(String(50),nullable=False)
    addresses=relationship("Address",backref="user",cascade="all,delete-orphan")

class Address(Base):
    __tablename__='address'
    id=Column(Integer,primary_key=True) #@ReservedAssignment
    user_id=Column(Integer,ForeignKey('user.id'),nullable=False)
    street=Column(String(50))
    city=Column(String(50))
    state=Column(CHAR(2))
    zip=Column(String(15)) #@ReservedAssignment



class ORM:
    def __init__(self):
        #self.engine=create_engine("sqlite:///:memory:",echo=True)
        self.engine=create_engine("mysql+mysqldb://root:biojava@localhost/test")
        
    def create_table(self):
        Base.metadata.create_all(self.engine)
        
    def create_session(self):
        Session = sessionmaker(self.engine)
        self.session = Session()
        
def main():
    orm = ORM()
    orm.create_table()
    orm.create_session()
    

if __name__ =='__main__':
    main()
    
