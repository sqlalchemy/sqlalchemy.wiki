# -*- encoding:utf-8 -*-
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

    def __init__(self,id,username): #@ReservedAssignment
        self.id=id;
        self.username=username

    def __str__(self):
        return '{} {}'.format(self.id,self.username)

class Address(Base):
    __tablename__='address'
    id=Column(Integer,primary_key=True) #@ReservedAssignment
    user_id=Column(Integer,ForeignKey('user.id'),nullable=False)
    street=Column(String(50))
    city=Column(String(50))
    state=Column(CHAR(50))
    zip=Column(String(15)) #@ReservedAssignment

    def __init__(self,id,user_id,street,city,state,zip): #@ReservedAssignment
        self.id=id
        self.user_id=user_id
        self.street=street
        self.city=city
        self.state=state
        self.zip=zip

# I can't read Chinese characters, so I am using
# variables which I can compare
u = u'李小龙'
a1, a2, a3 = u'回龙观',u'北京',u'北京'
def eq_(a, b):
    assert a == b, "%r != %r" % (a, b)

class ORM:
    def __init__(self):
        # 1. convert_unicode must be used, or the Unicode type above in place of String
        # for each column.  Documentation:  http://www.sqlalchemy.org/docs/core/types.html#sqlalchemy.types.Unicode
        # http://www.sqlalchemy.org/docs/core/engines.html#engine-creation-api
        #
        # 2. optionally, turn off MySQLdb's unicode functionality, though SQLA
        # passes a bytestring here in any case.  documentation: 
        # http://www.sqlalchemy.org/docs/dialects/mysql.html#character-sets
        self.engine=create_engine("mysql://scott:tiger@localhost/test?use_unicode=0", encoding='utf8', convert_unicode=True, echo=True)

    def create_table(self):
        Base.metadata.drop_all(self.engine)
        Base.metadata.create_all(self.engine)

    def create_session(self):
        Session = sessionmaker(self.engine)
        self.session = Session()

    def populate_data(self):
        user=User(None,u'李小龙')
        self.session.add(user)
        self.session.add(Address(None,1,a1, a2, a3,'100028'))
        self.session.commit()

    def find_all_user(self):
        for user in self.session.query(User):
            eq_(user.username, u)
            eq_(user.addresses[0].street, a1)
            eq_(user.addresses[0].city, a2)
            eq_(user.addresses[0].state, a3)

def main():
    orm = ORM()
    orm.create_table()
    orm.create_session()
    orm.populate_data()
    orm.find_all_user()


if __name__ =='__main__':
    main()

