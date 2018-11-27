from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, validates
from sqlalchemy import func

Base = declarative_base()
engine = create_engine('sqlite:///:memory:', echo=True)
Session = sessionmaker(bind=engine)

class Test(Base):
    __tablename__ = 'tests'

    id = Column(Integer, primary_key=True)
    data = Column(String(32))

    def __init__(self, data):
        self.data = data

    @validates('data')
    def _set_data(self, key, value):
        print "Validating: %s\nType is: %s" % (value, type(value))
        data = value + value
        return data

if __name__ == '__main__':
    Base.metadata.create_all(engine)
    session = Session()
    
    t = Test('bar')
    t = session.merge(t)
#    session.add(t)
    session.commit()
