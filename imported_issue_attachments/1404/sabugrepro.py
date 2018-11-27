#!/usr/bin/env python

from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.databases.mysql import *
import sqlalchemy.ext.declarative

Base = sqlalchemy.ext.declarative.declarative_base()

BIT = MSBit
# If you uncomment the next line, this will work, if you leave it
# commented-out you'll get a big stacktrace from the joe =
# session.query(User).filter_by(name="Joe").one() line, ending in:
# TypeError: argument 2 to map() must support iteration 
#BIT = Boolean

class User(Base):
    __tablename__ = 'user'
    user_id = Column('user_id', Integer, primary_key=True)
    name = Column('name', String)
    active = Column('active', BIT, nullable=False, default=0)

if __name__ == '__main__':
    import unittest
    
    engine = create_engine('sqlite:///:memory:', echo=True)
    Session = scoped_session(sessionmaker(bind=engine))
    Base.metadata.bind = engine
    Base.metadata.create_all()

    class DBTest(unittest.TestCase):
        def test_pkid(self):
            user = User(name="Joe")
            session = Session()
            session.add(user)
            session.commit()
            session.close()
            session = Session()
            joe = session.query(User).filter_by(name="Joe").one()
            session.close()

    unittest.main()
