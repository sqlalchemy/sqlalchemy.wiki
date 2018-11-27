from datetime import datetime

from sqlalchemy import create_engine
from sqlalchemy import Column, Sequence
from sqlalchemy import types
from sqlalchemy.dialects import postgresql
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.mutable import Mutable

class MutableList(Mutable, list):
    @classmethod
    def coerce(cls, key, value):
        "Convert plain dictionaries to MutableList."

        if not isinstance(value, MutableList):
            if isinstance(value, list):
                return MutableList(value)

            # this call will raise ValueError
            return Mutable.coerce(key, value)
        else:
            return value

    def append(self, value):
        list.append(self, value)
        print("Detected a change!  letting the ORM know an event occurred...")
        self.changed()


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
    time = Column('completed',
            MutableList.as_mutable(
                    postgresql.ARRAY(types.DateTime, dimensions=1)))


meta.drop_all()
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
h.time.append(datetime(2013, 5, 1))


session.flush()
session.commit()
session.close()

session = Session()
h2 = session.query(History).first()
assert h2.name == "Blebleble"
assert h2.time[-1] == datetime(2013, 5, 1)
session.close()
