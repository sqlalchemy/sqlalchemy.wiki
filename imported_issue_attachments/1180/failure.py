# -*- coding: utf-8 -*-

from sqlalchemy.engine.url import URL
from sqlalchemy import create_engine
from sqlalchemy import Table, Column, Integer, String, Unicode, MetaData, ForeignKey
from sqlalchemy.orm import sessionmaker, mapper, dynamic_loader,backref, relation, composite, comparable_property, contains_eager,aliased
from sqlalchemy.sql import text, and_

class Application(object):

    url =  URL( drivername = 'mysql',
            username = 'root',
            password = '', 
            host = 'localhost',
            port = '3306',
            database = 'nwind_test',
            query = {'charset':'utf8'})

    def __init__(self,echo = True):
        engine = create_engine(Application.url,encoding = 'utf-8',echo = echo)
        Session = sessionmaker(bind=engine)
        self.session = Session()
        self.metadata = MetaData()
        self.metadata.bind = self.session.connection()
    
    def close(self):
        self.session.commit()
        self.session.close()


app = Application()
session = app.session
metadata = app.metadata

user = Table('user',metadata,
             Column('id',Integer,primary_key = True)
             )

entry = Table('entry',metadata,
              Column('id',Integer,primary_key = True),
              Column('owner_id',Integer,ForeignKey('user.id')),
              Column('parent_entry_id',Integer,ForeignKey('entry.id')),
              )


class User(object):pass
class Entry(object):pass

mapper(User,user)

mapper(Entry,entry,properties = {
    'parent_user': relation(User,lazy = False),
    'parent_entry': relation(Entry,remote_side = [entry.c.id], lazy = False)
})

metadata.create_all()

ParentEntry = aliased(Entry)
ParentUser = aliased(User)

#this is ok
query = session.query(Entry)\
            .outerjoin((ParentEntry, Entry.parent_entry_id == ParentEntry.id ))\
            .options(contains_eager('parent_entry',alias = ParentEntry))
query.all()
print "PASS1"

#this is ok

query = session.query(Entry)\
            .outerjoin((ParentUser, Entry.owner_id == ParentUser.id ))\
            .options(contains_eager('parent_user',alias = ParentUser)).limit(10).offset(3)

query.all()
print "PASS2"

#this fails
query = session.query(Entry)\
            .outerjoin((ParentEntry, Entry.parent_entry_id == ParentEntry.id ))\
            .options(contains_eager('parent_entry',alias = ParentEntry)).limit(10).offset(3)



query.all()
                
app.close()