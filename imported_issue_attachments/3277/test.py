from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship, backref, contains_eager
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import logging


Base = declarative_base()

db = create_engine('postgresql://plaes@localhost/plaes')
#db = create_engine('postgresql://scott:tiger@localhost/')

# create a configured "Session" class
Session = sessionmaker(bind=db)
session = Session()

logging.basicConfig()

class A(Base):
    __tablename__ = 'table_a'

    id = Column(Integer, primary_key=True)

    b_id = Column(Integer, ForeignKey('table_b.id'), nullable=True, unique=True)
    # Not sure whether lazy='joined' is really needed inside the backref...
    b = relationship("B", backref=backref("a", uselist=False, lazy='joined'), lazy='joined')

class B(Base):
    __tablename__ = 'table_b'

    id = Column(Integer, primary_key=True)
    # backref 'a'


if __name__ == '__main__':
    Base.metadata.create_all(db)
    session.commit()
    
    b_obj = B()
    a_obj = A()
    a_obj.b = b_obj
    session.add(a_obj)
    session.add(b_obj)


    for i in xrange(20):
        session.add(A())
    session.commit()

    session.expunge_all()

    logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)
    print("session.query(A)\n")

    t1 = session.query(A).first()
    print("GETTING t1", t1)
    print("GETTING t1.b.t1", t1.b.a)

    session.expunge_all()
    print("\nsession.query(A).options(contains_eager('b.a')\n")

    # Note, contains_eager() doesn't check whether parent could be NULL
    #t2 = session.query(A).options(contains_eager("b.a")).filter(A.b_id!=None).first()
    t2 = session.query(A).options(contains_eager("b.a")).first()
    print("GETTING t2", t2)
    print t2.b
    print("GETTING t2.b.t2", t2.b.a)
