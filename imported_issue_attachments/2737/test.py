import sqlalchemy
from sqlalchemy import create_engine
engine = create_engine('sqlite:///:memory:', echo=True)

print sqlalchemy.__version__

from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
Session = sessionmaker(bind=engine)

Base = declarative_base()

from sqlalchemy import Column, Integer, String, Boolean

class Test(Base):
    __tablename__ = 'test'

    id = Column(Integer, primary_key=True)
    a = Column(Boolean)
    b = Column(String)

Base.metadata.create_all(engine)

session = Session()

for i in range(10):
    t = Test(a=(i%2 == 0), b="a")
    session.add(t)

session.commit()

session.query(Test).filter(Test.a == False).update({"b":"b"})
