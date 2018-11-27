import datetime

from sqlalchemy import Column, MetaData
from sqlalchemy import create_engine
from sqlalchemy.dialects.oracle import TIMESTAMP
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import mapper, sessionmaker
from sqlalchemy.sql import func

import sqlalchemy

engine = create_engine('oracle://your_oracle')

metadata = MetaData()
Decl = declarative_base()

class Test(Decl):
    __tablename__ = 'test'
    a = Column(TIMESTAMP, primary_key=True)

metadata.drop_all(engine)
metadata.create_all(engine)

sess = sessionmaker(bind=engine)()

sess.add(Test(a=datetime.datetime.now()))

sess.commit()

sess.query(func.sysdate()-Test.a).scalar()      # Works
sess.query(func.current_date()-Test.a).scalar() # broken
