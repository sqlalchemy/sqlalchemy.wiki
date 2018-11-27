#! /usr/bin/env python
# -*- coding: utf-8 -*-
# $Id$
"""
Just a simple demo to show the different results with different MySQL
versions.
"""
import sys

import sqlalchemy
from sqlalchemy import (
    Column,
    ForeignKey,
    Integer,
    String,
    Table,
    create_engine,
    )
from sqlalchemy.orm import scoped_session, sessionmaker, relationship
from sqlalchemy.dialects.mysql import ENUM
from sqlalchemy.ext.declarative import declarative_base

CONNECTION_STRING = 'mysql://mysql_demo:D3m0P4ssz@localhost/mysql_demo'

engine = create_engine(CONNECTION_STRING, echo=True)
DBSession = scoped_session(sessionmaker(autocommit=False,
                                        autoflush=False,
                                        bind=engine))
Base = declarative_base(bind=engine)

# Association table.
activity_participant = Table(
    'activity_participant', Base.metadata,
    Column('activity_id', Integer, ForeignKey('activity.activity_id')),
    Column('user_id', Integer, ForeignKey('user.user_id')),
    mysql_engine='InnoDB',
    )

class ReprMixin(object):
    def _prepare_params(self, *args):
        return ', '.join(['{0}={1}' .format(name, repr(getattr(self, name)))
                          for name in args])
    
class User(ReprMixin, Base):
    __tablename__ = 'user'
    __table_args__ = {'mysql_engine': 'InnoDB'}

    user_id = Column(Integer, primary_key=True)
    name =  Column(String(50))

class Activity(ReprMixin, Base):
    __tablename__ = 'activity'
    __table_args__ = {'mysql_engine': 'InnoDB'}

    #{ Columns

    activity_id = Column(Integer, primary_key=True)
    name = Column(String(50))

    #}

    #{ Mapped attributes

    # Many-to-many Activity <-> Participant (User)
    participants = relationship(User, secondary=activity_participant,
                                backref='activities')
    #}

    #{ Methods
    def __repr__(self):
        return '{class_}({parameters})' \
               .format(class_=self.__class__.__name__,
                       parameters=self._prepare_params('activity_id', 'name'))
    
    #}

def main():
    """Module mainline (for standalone execution).
    """
    print('Python version: {python_version}\n'
          'SQLAlchemy version: {sa_version}\n'
          'MySQL version: {mysql_version}'
          .format(python_version=sys.version,
                  sa_version=sqlalchemy.__version__,
                  mysql_version=DBSession.execute('select version();').scalar(),
                  ))
    
    Base.metadata.drop_all()
    Base.metadata.create_all()
    
    user = User(name='Demo')
    DBSession.add(user)

    user_2 = User(name='Demo')
    DBSession.add(user_2)
    
    for n in xrange(4):
        activity = Activity(name='writing #{id}'.format(id=n))
        DBSession.add(activity)

        # If the following line is commented out, result is OK.
        activity.participants.append(user_2)
        
        if n % 2:
            activity.participants.append(user)
        
    DBSession.commit()
    
    user = DBSession.query(User).filter(User.name == 'Demo').first()
    assert user is not None
    
    print DBSession.query(Activity) \
          .filter(Activity.activity_id == 2) \
          .filter(Activity.participants.contains(user)) \
          .all()
    
if __name__ == "__main__":
    main()
