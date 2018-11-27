from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.ext.declarative import declarative_base

#engine = create_engine('mysql://root@localhost/test', echo=True)
engine = create_engine('sqlite:///memory', echo=True)

Base = declarative_base(bind = engine)

class A(Base):
    __tablename__ = "a"
    id = Column("id", Integer, primary_key = True)

    bs = relationship('B',
            secondary = "a2b",
            primaryjoin = "A.id == A2B.aid",
            secondaryjoin = "B.id == A2B.bid",
            lazy = "dynamic")

class B(Base):
    __tablename__ = "b"
    id = Column("id", Integer, primary_key = True)

class A2B(Base):
    __tablename__ = "a2b"
    id = Column("id", Integer, primary_key = True)
    aid = Column("aid", Integer, ForeignKey('a.id'))
    bid = Column("bid", Integer, ForeignKey('b.id'))


Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)
session = Session()

a1, a2 = A(), A()
b1, b2 = B(), B()

session.add(a1)
session.add(a2)
session.add(b1)
session.add(b2)

session.flush()

a1b1 = A2B()
a1b1.aid = a1.id
a1b1.bid = b1.id

a2b2 = A2B()
a2b2.aid = a2.id
a2b2.bid = b2.id

session.add(a1b1)
session.add(a2b2)

session.flush()

session.commit()

print a1.bs.all()
print a2.bs.all()
twobs =  a1.bs.union(a2.bs).all()
print twobs

assert b1 in twobs
assert b2 in twobs
