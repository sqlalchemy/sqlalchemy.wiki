from sqlalchemy import Column, Date, Table, Integer
from sqlalchemy import MetaData, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

import datetime

engine = create_engine('sqlite://', echo=True)
meta = MetaData(engine)

Base = declarative_base()

class table(Base):
	__tablename__ = 'test_table'
	id = Column(Integer, primary_key=True)
	start_date = Column(Date)
	end_date = Column(Date)

Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)
session = Session()

#empty table
print "empty table"
print session.query(table).all()

an_interval = table(start_date = datetime.datetime.now().date(), end_date = datetime.datetime(2016,05,31).date())
session.add(an_interval)
session.commit()

#populated table
print "populated table"
for interval in session.query(table).all():
	print interval.start_date, interval.end_date

#try a subtraction
print "interval delta"
for delta in session.query((table.end_date - table.start_date).label('delta')).all():
	print type(delta.delta), delta.delta