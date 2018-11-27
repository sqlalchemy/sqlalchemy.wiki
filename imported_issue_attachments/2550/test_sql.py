from sqlalchemy import create_engine, __version__
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Integer, Column
from sqlalchemy.orm import scoped_session
from sqlalchemy.orm.session import sessionmaker

print "Testing with SA %r" % __version__

Base = declarative_base()

class Test(Base):
  __tablename__ = 'testtable'
  
  id = Column(Integer, primary_key=True, autoincrement=True)
  val = Column(Integer)
  
  def __init__(self, val):
    self.val = val
  
engine = create_engine("sqlite:///", echo=False)
Base.metadata.bind = engine
Base.metadata.create_all()

Session = scoped_session(sessionmaker(autoflush=True))

# add a record, then flush delete() all records again.
# my expectancy is that this leaves me with an empty table.
t = Test(1)
Session.add(t)
for table in reversed(Base.metadata.sorted_tables):
  Session.execute(table.delete())
Session.flush()
print "expect 0, got", Session.query(Test).count() 

# make sure the table is clean before commencing the next test
for table in reversed(Base.metadata.sorted_tables):
  Session.execute(table.delete())
print "expect 0, got", Session.query(Test).count() 


# now, add it again but this time invoke count() before delete(); 
# this works as expected..
t = Test(1)
Session.add(t)
print "expect 1, got", Session.query(Test).count() 

for table in reversed(Base.metadata.sorted_tables):
  Session.execute(table.delete())
print "expect 0, got", Session.query(Test).count() 
