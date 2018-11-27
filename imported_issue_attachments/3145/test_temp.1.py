from sqlalchemy import Column, Integer, ForeignKey, String, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relation, sessionmaker, joinedload, backref, Session, aliased
from sqlalchemy.testing.fixtures import TestBase


Base = declarative_base()
class A(Base):
    __tablename__ = 'A'

    a_id = Column(Integer, autoincrement=True, primary_key=True)
    b_id = Column(Integer, ForeignKey('B.b_id', ondelete='CASCADE'), nullable=True)
    b = relation('B', backref=backref('a'))

class B(Base):
    __tablename__ = 'B'

    b_id = Column(Integer, autoincrement=True, primary_key=True)
    parent_id = Column(Integer, ForeignKey('B.b_id', ondelete='CASCADE'), nullable=True)
    name = Column(String, nullable=False)

    z = relation('BC', backref='b')
    children = relation('B', foreign_keys=[parent_id], backref=backref('parent', remote_side='B.b_id'))

class BC(Base):
    __tablename__ = 'BC'
    bc_id = Column(Integer, autoincrement=True, primary_key=True)
    b_id = Column(Integer, ForeignKey('B.b_id', ondelete='CASCADE'), nullable=True)
    c_id = Column(Integer, ForeignKey('C.c_id', ondelete='CASCADE'), nullable=True)
    value = Column(Integer, ForeignKey('C.c_id', ondelete='CASCADE'), nullable=False, default=1)

class C(Base):
    __tablename__ = 'C'
    c_id = Column(Integer, autoincrement=True, primary_key=True)
    name = Column(String, nullable=False)
    z = relation('BC', backref='c', foreign_keys=[BC.c_id])


class Test(TestBase):

    def test_bug(self):
        bm = B.__mapper__
        bmp = bm._props

        e = create_engine('sqlite://', echo=True)
        Base.metadata.create_all(e)
        session = Session(e)
        c = C(name = 'foo')
        b = B(name = 'b')
        session.add(b)
        session.flush()
        b.parent_id = b.b_id
        for n in xrange(2):
            session.add(B(parent=b, name='child %d'%(n,)))
            session.add(BC(b = b, c = c, value = n))
        session.add(A(b = b))

        # Bug is order-dependent, must sort the "z" property to the end
        bmp.sort()

        b_parent = aliased(B)
        res = session.query(A).join(A.b).join(b_parent, b_parent.b_id == B.parent_id).join(b_parent.z).filter(BC.value>0).options(joinedload('b').joinedload('parent').joinedload('z').joinedload('c')).all()

        print res

        for a in res:
            assert a.b.parent == a.b
            print a.b.parent.z
            for bc in a.b.parent.z:
                print bc.c

        assert False