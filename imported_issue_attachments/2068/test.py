from sqlalchemy import create_engine, Column, String, Integer
from sqlalchemy.orm import scoped_session, sessionmaker
from sqlalchemy.ext.declarative import declarative_base

engine = create_engine('sqlite://')
db_session = scoped_session(sessionmaker(autocommit=False,
                                         autoflush=False,
                                         bind=engine))
Base = declarative_base()
Base.query = db_session.query_property()

class Test(Base):
  __tablename__ = 'tests'
  
  id = Column(Integer, primary_key=True)
  type = Column(String(10), nullable=False)
  __mapper_args__ = {'polymorphic_on': type}

class Test2(Test):
  __mapper_args__ = {'polymorphic_identity': 'type1'}

class Test3(Test):
  __mapper_args__ = {'polymorphic_identity': 'type2'}


Base.metadata.create_all(bind=engine)

test = Test2()
db_session.add(test)
db_session.commit() # Passes

print "####################################################"

test = Test(type='type1')
db_session.add(test)
db_session.commit() # Breaks ! -> sqlalchemy.exc.IntegrityError: (IntegrityError) tests.type may not be NULL u'INSERT INTO tests (type) VALUES (?)' (None,)
