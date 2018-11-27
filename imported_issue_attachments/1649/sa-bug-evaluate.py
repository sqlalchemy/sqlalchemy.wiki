import sys

from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.ext.declarative import declarative_base

uri = 'sqlite:///:memory:'

Base = declarative_base()

class Group(Base):
    __tablename__ = 'group'
    id_group = Column(Integer, primary_key=True)
    open = Column(Boolean, nullable=False, default=False, server_default="0")
    

if __name__ == "__main__":
    strategy = sys.argv[1]   # "fetch" or "evaluate"
    engine = create_engine(uri)
    Base.metadata.bind = engine
    Base.metadata.create_all()
    db_session = sessionmaker()()

    g1 = Group(open=False)
    g2 = Group(open=True)
    db_session.add_all([g1, g2])
    db_session.flush()

    db_session.query(Group).update(dict(open=False), strategy)
    assert g1.open == False
    assert g2.open == False
