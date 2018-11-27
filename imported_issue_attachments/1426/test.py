import sqlalchemy
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, PickleType
from sqlalchemy.orm import sessionmaker
from werkzeug.contrib.cache import SimpleCache

print sqlalchemy.__version__

engine = sqlalchemy.create_engine('sqlite:///:memory:', echo=False)
Base = declarative_base()
metadata = Base.metadata

class Test(Base):
    __tablename__ = 'test'
    
    def __init__(self, pickle):
        self.pickle = pickle

    id = Column(Integer, primary_key=True)
    pickle = Column(PickleType, default={})

metadata.create_all(engine)

s = sessionmaker(bind=engine)()
x = Test({'foo':'bar'})
s.add(x)
s.commit()

cache = SimpleCache()
cache.set('foo', x)
s.expunge(x)
del x
x = cache.get('foo')
x = s.merge(x, dont_load=True)
