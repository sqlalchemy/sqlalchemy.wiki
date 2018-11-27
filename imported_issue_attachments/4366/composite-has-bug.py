from sqlalchemy import and_, create_engine, Integer, Column, ForeignKey
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.ext.declarative import declarative_base

engine = create_engine("sqlite:///", echo=True)
Base = declarative_base()
Base.metadata.bind = engine
Session = sessionmaker()
session = Session()


class D(Base):
    __tablename__ = 'd'
    id = Column(Integer, primary_key=True)


class C(Base):
    __tablename__ = 'c'
    id = Column(Integer, primary_key=True)
    d_id = Column(ForeignKey(D.id))


class B(Base):
    __tablename__ = 'b'
    id = Column(Integer, primary_key=True)
    c_id = Column(ForeignKey(C.id))


class A(Base):
    __tablename__ = 'a'
    id = Column(Integer, primary_key=True)
    b_id = Column(ForeignKey(B.id))
    
    d = relationship(
        'D',
        secondary="join(B, C)",
        primaryjoin="A.b_id == B.id",
        secondaryjoin="C.d_id == D.id",
        uselist=False)

    d_fixed = relationship(
        'D',
        secondary="join(B, C)",
        primaryjoin="A.b_id == B.id",
        secondaryjoin="and_(B.c_id == C.id, C.d_id == D.id)",
        uselist=False)



Base.metadata.create_all()

# This does what I'd expect
print session.query(A).join(A.d).filter(D.id==1)

# This doesn't include the B, C join condition
print session.query(A).filter(A.d.has(D.id==1))

# Making the explicit in secondary join seems to fix it:
print session.query(A).filter(A.d_fixed.has(D.id==1))

# But adds the B, C join condition a second time in this:
print session.query(A).join(A.d_fixed).filter(D.id==1)