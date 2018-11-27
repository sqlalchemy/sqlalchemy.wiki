import logging
import sqlalchemy
from sqlalchemy import *
from sqlalchemy.orm import *

metadata = MetaData()
table_a = Table('table_a', metadata,
    Column('assigned_id', Integer(), primary_key=True, autoincrement=False),
    Column('id', Integer(), primary_key=True, autoincrement=True),
    mysql_engine='InnoDB'
)

# Models
class ItemA(object):
    def __init__(self, name):
        self.name = name

# Mapping
mapper(ItemA, table_a)

# Init engine
engine = create_engine('mysql://localhost/sqltest', connect_args={'user':'root', 'passwd':''}, echo=True)
engine_logger = sqlalchemy.log.instance_logger(engine) 
engine_logger.setLevel(logging.DEBUG)
metadata.drop_all(engine)
metadata.create_all(engine)
session_factory = scoped_session(sessionmaker(bind=engine))
session = session_factory() 

itemA1 = ItemA(name = 'ItemA1')
session.add(itemA1)
session.commit()




