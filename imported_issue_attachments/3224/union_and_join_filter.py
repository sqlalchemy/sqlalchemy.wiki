from __future__ import absolute_import

from sqlalchemy import Column, String, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
import sqlalchemy
import sqlalchemy.orm
import uuid

engine = sqlalchemy.create_engine('sqlite://')
Session = sqlalchemy.orm.sessionmaker(bind = engine)

Base = declarative_base()

class A(Base):
    __tablename__ = 'a'

    id = Column(String, primary_key = True)

class B(Base):
    __tablename__ = 'b'

    id = Column(String, primary_key = True)
    a_id = Column(String, ForeignKey(A.id), nullable=False)

if __name__ == '__main__':
    Base.metadata.create_all(engine)

    session = Session()

    # Setup
    session.add(A(id='1'))
    session.add(A(id='2'))
    session.add(B(id='1',a_id='1'))
    session.add(B(id='2',a_id='2'))

    print "Correct"
    print session.query(B).count()
    print session.query(B).filter(B.a_id=='2').count()
    print session.query(B).join(A).count()
    print session.query(B).join(A).filter(A.id == '2').count()

    print session.query(B).join(A).union(session.query(B).join(A)).filter(B.id == '2').count()

    print "Wrong"
    print session.query(B).join(A).union(session.query(B).join(A)).filter(A.id == '2').count()
    print session.query(B).join(A).union(session.query(B).join(A)).filter(A.id == '2')
