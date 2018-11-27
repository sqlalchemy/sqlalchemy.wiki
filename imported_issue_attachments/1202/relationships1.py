import testenv; testenv.configure_for_tests()
from testlib import testing
from testlib.sa import Table, Column, Integer, String, ForeignKey
from testlib.sa.orm import mapper, relation, create_session
from orm import _base


class RelationTest(_base.MappedTest):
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

    run_setup_mappers = 'once'
    run_inserts = 'once'
    run_deletes = None

    def define_tables(self, metadata):
        Table("tbl_a", metadata,
            Column("id", Integer, primary_key=True),
            Column("name", String(128)))
        Table("tbl_b", metadata,
            Column("id", Integer, primary_key=True),
            Column("tbl_a_id", Integer, ForeignKey("tbl_a.id"), nullable=False),
            Column("name", String(128)))

    def setup_classes(self):
        class A(_base.Entity):
            pass
        class B(_base.Entity):
            pass

    @testing.resolve_artifact_names
    def setup_mappers(self):
        mapper(A, tbl_a, properties=dict(
            b_rows=relation(B,  backref="a_row")))
        mapper(B, tbl_b)

    @testing.resolve_artifact_names
    def insert_data(self):
        session = create_session()
        a = A(name='a1')
        session.add(a)
        session.flush()


    @testing.resolve_artifact_names
    def testMapperRelation(self):
        session = create_session()
        a = session.query(A).filter_by(name='a1').one()
        b = B(name='c2')
        b.tbl_a_id = a.id
        session.add(b)
        session.flush([b])
        assert b.a_row == a
        assert b in a.b_rows

if __name__ == "__main__":
    testenv.main()
