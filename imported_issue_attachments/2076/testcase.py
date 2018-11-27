import subprocess

from sqlalchemy import Column, Text, Integer, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import deferred, sessionmaker

SqlaBaseClass = declarative_base()

class SomeData(SqlaBaseClass):
    __tablename__ = 'ohai'
    pid      = Column(Integer, primary_key=True)
    sometext = deferred(Column(Text(convert_unicode=True)))

if __name__ == "__main__":
    eng = create_engine("sqlite://") # works fine with mysql://user:pass@hostname/database
    ses = (sessionmaker(bind=eng))()
    SomeData.metadata.create_all(eng)

    strval = u'\xac'
    s = SomeData()
    s.sometext = strval
    ses.add(s)  
    ses.commit()  # works

    strval = "\xac"
    s = SomeData()
    s.sometext = strval

    ses.add(s)
    ses.commit() # fails for sqlite; succeeds for mysql
