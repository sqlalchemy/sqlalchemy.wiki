from __future__ import absolute_import

from sqlalchemy import Column, String, event, exc
from sqlalchemy.ext.declarative import declarative_base
import sqlalchemy
import sqlalchemy.orm
import uuid

engine = sqlalchemy.create_engine('sqlite://')
Session = sqlalchemy.orm.sessionmaker(bind = engine)

Base = declarative_base()

class Broken(Base):
    __tablename__ = 'broken'

    id = Column(String, primary_key = True)
    name = Column(String, nullable = False, unique = True)

    __mapper_args__ = {
        'order_by': 'Broken.name',
    }

class NotBroken(Base):
    __tablename__ = 'not_broken'

    id = Column(String, primary_key = True)
    name = Column(String, nullable = False, unique = True)

if __name__ == '__main__':
    Base.metadata.create_all(engine)

    session = Session()

    print session.query(NotBroken).all()
    print session.query(Broken).all()
    print session.query(NotBroken).union(session.query(NotBroken)).order_by(NotBroken.name).all()
    print session.query(Broken).union(session.query(Broken)).all()
