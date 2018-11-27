from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.ext.declarative import declarative_base
import unittest

import warnings
warnings.filterwarnings("error")

class TestUnlink(unittest.TestCase):
    def setUp(self):
        Base= declarative_base()

        global A, B, s
        class A(Base):
            __tablename__ = "a"

            id = Column(Integer, primary_key=True)
            bs = relationship("B")

        class B(Base):
            __tablename__ = "b"

            id = Column(Integer, primary_key=True)

            a_id = Column(Integer, ForeignKey('a.id'))

        e = create_engine("sqlite://")
        Base.metadata.create_all(e)
        s = Session(e)

    def test_expired(self):
        a1 = A()
        coll = a1.bs
        a1.bs.append(B())

        s.add(a1)
        s.commit()

        self.assertRaises(
            Warning,
            coll.append, B()
        )

    def test_replaced(self):
        a1 = A()
        coll = a1.bs
        a1.bs.append(B())
        a1.bs = []
        # a bulk replace empties the old collection
        assert len(coll) == 0
        coll.append(B())
        assert len(coll) == 1

    def test_pop_existing(self):
        a1 = A()
        coll = a1.bs
        a1.bs.append(B())

        s.add(a1)
        s.flush()
        s.query(A).populate_existing().all()
        self.assertRaises(
            Warning,
            coll.append, B()
        )

    def test_ad_hoc_lazy(self):
        A.bs = relationship("B", lazy=None)
        a1 = A()
        coll = a1.bs
        a1.bs.append(B())
        s.add(a1)
        s.flush()

        s.query(A).options(lazyload(A.bs)).populate_existing().all()
        self.assertRaises(
            Warning,
            coll.append, B()
        )

if __name__ == '__main__':
    unittest.main()