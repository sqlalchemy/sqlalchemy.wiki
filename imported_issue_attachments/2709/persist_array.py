from datetime import datetime

from sqlalchemy import create_engine
from sqlalchemy import Column, Sequence
from sqlalchemy import types
from sqlalchemy.dialects import postgresql
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

"""This is a test case for Postgres ARRAY ORM persistance bug."""

Base = declarative_base()
meta = Base.metadata

engine_url = 'postgresql://scott:tiger@localhost/test'
engine = create_engine(engine_url)
meta.bind = engine

Session = sessionmaker(autoflush=False)


class History(Base):
    __tablename__ = 'history'

    id = Column(types.Integer, Sequence('history_seq'), primary_key=True)

    name = Column(types.String(25), nullable=False)
    time = Column(
            'completed',
            postgresql.ARRAY(types.DateTime, dimensions=1))


meta.create_all()

history = History(
    name='Ahahaha',
    time=[
        datetime(2013, 1, 1),
        datetime(2013, 2, 1),
        datetime(2013, 4, 1),
    ])


session = Session()
session.add(history)
session.flush()
session.commit()
session.close()

session = Session()
h = session.query(History).first()
# Change the name just for fun...
h.name = "Blebleble"
# This change to ARRAY won't be persisted
h.time.append(datetime(2013, 5, 1))

# Changing list id won't help to persist time change
#h.time = h.time[:]

# If convert value to tuple, it will get persisted!
#h.time = tuple(h.time)

session.flush()
session.commit()
session.close()

session = Session()
h2 = session.query(History).first()
assert h2.name == "Blebleble"
assert type(h2.time) == list
assert h2.time[-1] == datetime(2013, 5, 1)
session.close()
