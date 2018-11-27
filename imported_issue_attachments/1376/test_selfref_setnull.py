from sqlalchemy import *
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relation, backref, sessionmaker

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    name = Column(String)

    user_id = Column(Integer, ForeignKey('users.id'))
    user = relation('User', backref=backref('children'), remote_side=[id])

    def __init__(self, name):
        self.name = name

class Address(Base):
    __tablename__ = 'addresses'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'))

    user = relation(User, backref=backref('addresses', order_by=id))

    def __init__(self, name):
        self.name = name

metadata = Base.metadata
Session = sessionmaker()
session = Session()

if __name__ == '__main__':
    metadata.bind = "sqlite:///"
    metadata.bind.echo = True
    metadata.create_all()

    u1 = User('u1')
    u2 = User('u2')
    a1 = Address('a1')
    a1.user = u1
    u2.user = u1
    session.add(u1)
    session.add(u2)
    session.add(a1)
    session.commit()
    session.expunge_all()

    # ----
    u = session.query(User).filter_by(name='u1').one()
    session.delete(u)
    session.flush()
    session.commit()
    session.expunge_all()

    a = session.query(Address).filter_by(name="a1").one()
    # works
    assert a.user_id is None

    u2 = session.query(User).filter_by(name="u2").one()
    # fails
    assert u2.user_id is None
