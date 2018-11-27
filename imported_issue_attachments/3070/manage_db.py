"""
    Creates all needed tables
"""
from sqlalchemy.engine import create_engine
from sqlalchemy.ext.declarative.api import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql.schema import Column, ForeignKey
from sqlalchemy.sql.sqltypes import Integer

Base = declarative_base()


class User(Base):

    __tablename__ = 'user'

    id = Column(Integer, primary_key=True)

    account_id = Column(Integer, ForeignKey('account.id'))

    __table_args__ = {'schema': 'test'}


class Account(Base):

    __tablename__ = 'account'
    id = Column(Integer, primary_key=True)


    user = relationship(User)

    __table_args__ = {'schema': 'test'}


def dump(sql, *multiparams, **params):
    print sql.compile(dialect=engine.dialect)

engine = create_engine('postgresql://', strategy='mock', executor=dump)
Base.metadata.create_all(engine, checkfirst=False)

