from sqlalchemy import Table, Column, Integer, ForeignKey, create_engine
from sqlalchemy.orm import contains_eager, joinedload, mapper, relationship, sessionmaker
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class C(Base):
    __tablename__ = 'c'
    id = Column(Integer, primary_key=True)

class B(Base):
    __tablename__ = 'b'
    id = Column(Integer, primary_key=True)
    c_id = Column(Integer, ForeignKey(C.id), nullable=False)

class A(Base):
    __tablename__ = 'a'
    id = Column(Integer, primary_key=True)
    b_id = Column(Integer, ForeignKey(B.id), nullable=True)

B.c = relationship(C, backref='bs', innerjoin=True)
A.b = relationship(B, backref='as')

if __name__ == '__main__':
    engine = create_engine("sqlite:///:memory:", echo=True)
    Base.metadata.create_all(engine)

    sess = sessionmaker(engine)()

    c = C()
    sess.add(c)

    b = B(c=c)
    sess.add(b)

    a1 = A(b=b)
    sess.add(a1)
    a2 = A()
    sess.add(a2)

    print ">>> committing"
    sess.commit()

    a1, a2 = sess.query(A).all()

    print a1
    print a1.b
    print a1.b.c
    print a2
    print a2.b

    print ">>> expiring"
    sess.expire_all()

    a1, a2 = sess.query(A) \
        .outerjoin(A.b) \
        .options(contains_eager(A.b)) \
        .options(joinedload(A.b, B.c)) \
        .all()

    print a1
    print a1.b
    print a1.b.c
    print a2
    print a2.b

    print ">>> dropping tables"
    Base.metadata.drop_all(engine)
