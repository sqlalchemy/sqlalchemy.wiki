import testenv; testenv.configure_for_tests()
from sqlalchemy import *
from sqlalchemy import exceptions, types
from sqlalchemy.orm import *
from sqlalchemy.orm import collections
from sqlalchemy.orm.collections import collection
from testlib import *
from testlib import fixtures

class A(object):
    pass
class B(object):
    pass

class RelationTest(TestBase):
    """An extended topological sort test

    This is essentially an extension of the "dependency.py" topological sort
    test.  In this test, a table is dependent on two other tables that are
    otherwise unrelated to each other.  The dependency sort must insure that
    this childmost table is below both parent tables in the outcome (a bug
    existed where this was not always the case).

    While the straight topological sort tests should expose this, since the
    sorting can be different due to subtle differences in program execution,
    this test case was exposing the bug whereas the simpler tests were not.
    """

    def setUpAll(self):
        global metadata, tbl_a, tbl_b

        metadata = MetaData()
        tbl_a = Table("tbl_a", metadata,
            Column("id", Integer, primary_key=True),
            Column("name", String(128)),)
        tbl_b = Table("tbl_b", metadata,
            Column("id", Integer, primary_key=True),
            Column("tbl_a_id", Integer, ForeignKey("tbl_a.id"), nullable=False),
            Column("name", String(128)),)

    def setUp(self):
        global session
        session = create_session(bind=testing.db)
        conn = testing.db.connect()
        conn.create(tbl_a)
        conn.create(tbl_b)
        mapper(A, tbl_a, properties=dict(
            b_rows=relation(B,  backref="a_row")))
        mapper(B, tbl_b)
        global a
        a = A(); a.name = "a1"
        session.save_or_update(a)
        session.flush()

    def tearDown(self):
        conn = testing.db.connect()
        conn.drop(tbl_b)
        conn.drop(tbl_a)

    def tearDownAll(self):
        metadata.drop_all(testing.db)

    def testMapperRelation(self):
        a1 = session.query(A).filter_by(name='a1').one()
        b = B()
        b.name = "c2"
        b.tbl_a_id = a1.id
        session.save_or_update(b)
        session.flush([b])
        assert b.a_row == a
        assert b in a1.b_rows

if __name__ == "__main__":
    testenv.main()
