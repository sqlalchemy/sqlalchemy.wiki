from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql.schema import Column, UniqueConstraint
from sqlalchemy.sql.sqltypes import Integer, String

engine = create_engine('sqlite:///:memory:', echo=True)

Base = declarative_base()


class Model(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    name = Column(String)
    order = Column(Integer)

    __table_args__ = (UniqueConstraint('order', name='single_occurrence_of_order', deferrable=True),)


if __name__ == "__main__":
    Base.metadata.create_all(engine)


