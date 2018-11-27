from sqlalchemy import *
from sqlalchemy.orm import mapper, sessionmaker
from test.lib import *
from sqla_hierarchy import *


class ResultMapRegressionTest(fixtures.TestBase):

    def setUp(self):
        self.t = Table(
            't',
            MetaData(),
            Column('id', Integer, primary_key=True),
            Column('ordering', Integer, nullable=False),
            Column('parent_id', Integer, ForeignKey('t.id'))
        )
        self.session = sessionmaker(engines.testing_engine())()
        self.t.create(self.session.connection())
        self.session.execute(self.t.insert(), [
            {'id': 0, 'ordering': 0},
            {'id': 1, 'ordering': 1, 'parent_id': 0},
            {'id': 2, 'ordering': 2, 'parent_id': 1},
            {'id': 3, 'ordering': 3, 'parent_id': 0}
        ])

    def tearDown(self):
        self.t.drop(self.session.connection())
        self.session.commit()

    @testing.only_on('postgresql', 'foo')
    def test_sqla_hierarchy_union_failure_case(self):
        class T(object):
            pass
        t = self.t
        mapper(T, t)
        stmt = select([t.c.id]).where(t.c.id != literal_column('0'))
        stmt = Hierarchy(self.session, t, stmt)
        stmt = select(stmt.c.keys() + [
            not_(literal_column('id') == 3).label('is_big')
            ],
            from_obj=stmt.alias()
        )
        a = self.session.query(T).from_statement(stmt).all()
        eq_(len(a), 2)

