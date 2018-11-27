
from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.ext.declarative import declarative_base

engine = create_engine("sqlite:///")
Session = sessionmaker(bind=engine)
Base = declarative_base()

class A(Base):
    __tablename__ = 'a'
    a_id = Column(Integer, primary_key=True)

    bfromas = relationship('BFromA', viewonly=True)
    
class AB(Base):
    __tablename__ = 'ab'
    a_id = Column(None, ForeignKey('a.a_id'), primary_key=True)
    b_id = Column(None, ForeignKey('b.b_id'), primary_key=True)

    a = relationship('A')
    b = relationship('B')
    
class B(Base):
    __tablename__ = 'b'
    b_id = Column(Integer, primary_key=True)

class C(Base):
    __tablename__ = 'c'
    c_id = Column(Integer, primary_key=True)
    b_id = Column(Integer, ForeignKey('b.b_id'))
    
class BFromA(Base):
    __table__ = join(AB, B)

    b_id = column_property(AB.b_id, B.b_id)

    exists_c = column_property(exists().select_from(C).where(C.b_id == B.b_id))
    
Base.metadata.create_all(engine)

session = Session()
session.add(AB(a=A(), b=B()))
session.commit()
session.close()

engine.echo = True
session = Session()


if __name__ == '__main__':
    print('**Lazy load:\n')
    session.query(BFromA).first()
    print('\n**Joined load str():\n')
    print(session.query(A).options(joinedload('bfromas')))
    print('\n**Joined load:\n')
    session.query(A).options(joinedload('bfromas')).all()
    print('\n**Subqueryload:\n')
    session.query(A).options(subqueryload('bfromas')).all()
