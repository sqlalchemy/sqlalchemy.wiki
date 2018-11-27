from sqlalchemy import create_engine
from sqlalchemy import Column, Integer, String

from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Sequence
from sqlalchemy.orm import sessionmaker


import enum

class My(enum.IntEnum):
	a = 1


### this works as expected
#engine = create_engine('sqlite:///:memory:', echo=True)
### this will fail
engine = create_engine('mysql://xxx:xxx@localhost/xxx', echo=True)

Base = declarative_base()

class Simple(Base):
	__tablename__ = 'simple'

	id = Column(Integer, Sequence('user_id_seq'), primary_key=True)
	stuff = Column(Integer)

Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)
session = Session()

o = Simple(stuff=1)
session.add(o)
session.flush()

print('============ int ======')
print(session.query(Simple).filter(Simple.stuff == 1).all())
## finds 1 object with both engines

print('============ enum =====')
print(session.query(Simple).filter(Simple.stuff == My.a).all())
## finds 1 object only with sqlite

