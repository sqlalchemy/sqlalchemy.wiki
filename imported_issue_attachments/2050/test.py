#! /usr/bin/python

from datetime import datetime

from sqlalchemy import create_engine
from sqlalchemy import Column
from sqlalchemy import DateTime
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import MetaData
from sqlalchemy import PickleType
from sqlalchemy import String
from sqlalchemy import Table
from sqlalchemy import Text

from sqlalchemy.ext.declarative import declarative_base

from sqlalchemy.orm import deferred
from sqlalchemy.orm import relation
from sqlalchemy.orm import backref
from sqlalchemy.orm import sessionmaker

SqlaBaseClass = declarative_base()
class SomeClass(SqlaBaseClass):
    # private-ish
    __tablename__ = 'results'
    rid         = Column(Integer, primary_key=True)
    metadata    = Column(PickleType())


