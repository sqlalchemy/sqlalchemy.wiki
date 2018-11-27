#!/usr/bin/env python

from sqlalchemy import create_engine, Column, Integer, String, MetaData
from sqlalchemy.orm import class_mapper
from sqlalchemy.orm.session import sessionmaker
from sqlalchemy.ext.declarative import declarative_base


engine = create_engine('sqlite:///:memory:', echo=True)
metadata = MetaData(bind=engine)
Base = declarative_base(metadata=metadata)


class UserPolymorphicMap(object):
    """ Polymorphic map """
    def __getitem__(self, key):
        if key is None:
            return class_mapper(InactiveUser)
        return class_mapper(ActiveUser)


class User(Base):
    """ Base user """
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    name = Column(String)
    fullname = Column(String)
    password = Column(String)
    status_id = Column(Integer)

    __mapper_args__ = {'polymorphic_on': status_id,
                       '_polymorphic_map': UserPolymorphicMap()}

    def __init__(self, **kw):
        for key, value in kw.items():
            if hasattr(self, key):
                setattr(self, key, value)


class ActiveUser(User):
    """ Active user """


class InactiveUser(User):
    """ Inactive user """


metadata.create_all()
Session = sessionmaker(bind=engine)
session = Session()
active_user = ActiveUser(
    name='hp',
    fullname='Hans-Peter',
    password='abcdefg',
    status_id=1
)
inactive_user = InactiveUser(
    name='fj',
    fullname='Franz-Josef',
    password='abcdefg',
    status_id=None
)
assert active_user.status_id == 1
assert inactive_user.status_id is None
session.add_all((active_user, inactive_user))

out_active_user, out_inactive_user = session.query(User).all()
assert out_active_user.status_id == 1, \
       u'status_id has not been committed as set'
assert out_inactive_user.status_id is None, \
       u'status_id has not been committed as set'
session.close()