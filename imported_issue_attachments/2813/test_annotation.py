from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import (
    create_session,
    relationship,
    foreign,
    remote,
    )
from sqlalchemy.schema import Column
from sqlalchemy.types import Integer

Base = declarative_base()

class TableOne(Base):
    __tablename__ = 'One'
    id = Column(Integer, primary_key=True)
    x = Column(Integer, nullable=False)

class TableTwo(Base):
    __tablename__ = 'Two'
    id = Column(Integer, primary_key=True)
    x = Column(Integer, nullable=False)
    r = relationship(TableOne,
                     primaryjoin=(remote(TableOne.x) == foreign(x)))

query = create_session().query(TableTwo).join('r')
print query
