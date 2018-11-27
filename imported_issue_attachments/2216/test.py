'''
Created on Jul 12, 2011

@author: taras
'''

from sqlalchemy import Table, Column, Integer, UnicodeText, MetaData, ForeignKey
from sqlalchemy.orm import mapper, sessionmaker

from sqlalchemy import create_engine
engine = create_engine('postgresql://localhost/bungeni-test', echo=True)

metadata = MetaData()
metadata.bind = engine
test_table = Table('test123', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', UnicodeText),
)

class TestObject(object):
    pass

    def __str__(self):
        return self.name
    
mapper(TestObject, test_table)
Session = sessionmaker()
Session.configure(bind=engine)
session = Session()

metadata.drop_all()
metadata.create_all()

######################### All OK  ###########################################
ob = TestObject()
ob.name = "TestObject Text"
session.add(ob)
session.flush()

print session.query(TestObject).all()
print type(session.query(TestObject).first().name)
########################## All BAD  ########################################
class UnicodeSubType(unicode):
    
    _bad_attribute = None
    
    def __new__(cls, ustr, bad_attribute=None):
        self = unicode.__new__(cls, ustr)
        self._bad_attribute = bad_attribute
        return self

ob = TestObject()
ob.name = UnicodeSubType("TestObject Text")
session.add(ob)
session.flush()

print session.query(TestObject).all()
print type(session.query(TestObject).first().name)

##########################  How To Avoid #####################################
from sqlalchemy.types import TypeDecorator, UnicodeText
class I18nAwareUnicodeText(TypeDecorator):
    
    impl = UnicodeText
    
    def process_bind_param(self, value, dialect):
        if isinstance(value, Message):
            value = unicode(value)
        return value

# And use this decorator in the table. It will work.