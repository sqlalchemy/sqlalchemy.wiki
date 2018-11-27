import threading
import eventlet
from eventlet import greenthread
from eventlet import greenpool
import sqlalchemy
from sqlalchemy import *
from sqlalchemy.orm import sessionmaker, mapper  
import time
import logging
logging.basicConfig(level=logging.DEBUG)
logging.getLogger('sqlalchemy.pool').setLevel(logging.DEBUG)
logging.getLogger('sqlalchemy.engine').setLevel(logging.DEBUG)
logging.getLogger('sqlalchemy.dialects').setLevel(logging.DEBUG)
logging.getLogger('sqlalchemy.orm').setLevel(logging.DEBUG)
logging.getLogger('sqlalchemy.dialects.postgresql').setLevel(logging.DEBUG)
import time
import datetime
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String,Table,MetaData,ForeignKey
from sqlalchemy import func,select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import relationship
from sqlalchemy.orm import backref
from sqlalchemy.pool import NullPool
from sqlalchemy.pool import QueuePool
import multiprocessing



class Test(object):
    def __init__(self, f1, f2, f3):
        self.f1 = f1
        self.f2 = f2
        self.f3 = f3 


def get_session(engine):
    Session =  sessionmaker(engine, autocommit=True)
    return Session()

def operate_db(**kwargs):
    id = kwargs["id"]
    print "in operate_db" + str(id)
    session = kwargs["session"]
    session.begin()
    query = session.query(Test).all()
    print engine.pool.status(), "before sleep dump_table1 connection object id ",engine.pool._creator
    greenthread.sleep(20)
    print engine.pool.status(), "after sleep dump_table1 connection object id ",engine.pool._creator
    session.rollback()
    print engine.pool.status(), "after commit dump_table1 connection object id ",engine.pool._creator
    print "out operate_db" + str(id)
    
def _thread_done(gt, *args, **kwargs):
    pass

engine = create_engine('postgres://xxx:xxx@xxx.xxx.xxx.xxx:5433/test96',pool_size=2, echo=True,echo_pool=True,pool_recycle=5,max_overflow=0)
engine.echo= True
metadata = MetaData()

table = Table('test', metadata,
                Column('f1', Integer, primary_key=True),
                Column('f2', Integer),
                Column('f3', Integer)
             )
metadata.create_all(engine)

mapper(Test, table)


thread_groups = greenpool.GreenPool(2)
       
    
def _thread_done(gt, *args, **kwargs):
    pass

tg1 = thread_groups.spawn(operate_db, id = 1, session = get_session(engine))
tg1.link(_thread_done,  group=thread_groups, thread=tg1)

tg2 = thread_groups.spawn(operate_db, id = 2, session = get_session(engine))
tg2.link(_thread_done,  group=thread_groups, thread=tg2)

greenthread.sleep(10)

# green thread was killed here, and the connection was in "idle in transaction"
greenthread.kill(tg1)
greenthread.kill(tg2)
print "kill success!"
greenthread.sleep(10)
# create a new transaction , which will raise  QueuePool limit error
tg3 = thread_groups.spawn(operate_db, id = 3, session = get_session(engine))
tg3.link(_thread_done,  group=thread_groups, thread=tg3)
print engine.pool.status(), "in main dump_table1 connection object id ",engine.pool._creator
greenthread.sleep(1)