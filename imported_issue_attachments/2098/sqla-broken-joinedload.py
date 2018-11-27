from sqlalchemy import Table, Column, Integer, ForeignKey, create_engine
from sqlalchemy.orm import joinedload, mapper, relationship, sessionmaker
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class A(Base):
    __tablename__ = 'a'
    id = Column(Integer, primary_key=True)

class AB(Base):
    __tablename__ = 'ab'
    id = Column(Integer, primary_key=True)
    a_id = Column(Integer, ForeignKey(A.id))
    c = Column(Integer)

class AC(Base):
    __tablename__ = 'ac'
    id = Column(Integer, primary_key=True)
    a_id = Column(Integer, ForeignKey(A.id))

class ACD(Base):
    __tablename__ = 'acd'
    id = Column(Integer, primary_key=True)
    ac_id = Column(Integer, ForeignKey(AC.id))

AB.a = relationship(A, backref='b')

AC.a = relationship(A, backref='c')
ACD.c = relationship(AC, backref='d')

if __name__ == '__main__':
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    sess = sessionmaker(engine)()

    a = A(
        b = [
            AB(c = 5),
        ],
        c = [
            AC(d = [ACD()]),
        ],
    )
    sess.add(a)

    print ">>> committing"
    sess.commit()

    a, = sess.query(A).all()

    print a
    print a.b
    print a.b[0].c
    print a.c
    print a.c[0].d

    print ">>> expiring"
    sess.expire_all()

    a, = sess.query(A).options(
        joinedload('c.d'),
    ).all()

    print a
    print a.b
    print a.b[0].c
    print a.c
    print a.c[0].d

    print ">>> dropping tables"
    Base.metadata.drop_all(engine)
