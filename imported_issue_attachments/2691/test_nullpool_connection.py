#!/usr/bin/env python
import tempfile
from sqlalchemy.pool import NullPool
from sqlalchemy.engine import create_engine
from sqlalchemy import Column, Integer
from sqlalchemy.ext.declarative import declarative_base

# dummy class just so there's something to query over
Base = declarative_base()
class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)

# problem seems to require NullPool
# happens under at least postgres & sqlite
# (since NullPool doesn't play nice with in-memory sqlite db, using file db)
path = tempfile.mktemp(".sqlite")
engine = create_engine("sqlite:///" + path, poolclass=NullPool)
Base.metadata.create_all(engine)

# seems to require an iterator to a query be left over after session rolls back.
# if the query itself is left over, the bug doesn't occur.
from sqlalchemy.orm import sessionmaker
Session = sessionmaker(bind=engine)
session = Session()
itr = iter(session.query(User))
session.rollback()

# bug:
# this is trying to throw "sqlalchemy.exc.ProgrammingError: (ProgrammingError) Cannot operate on a closed database. None None",
# but hits AttributeError inside Connection._handle_dbapi_error()
list(itr)
