from testbase import PersistTest, AssertMixin
import testbase

from sqlalchemy import *
from sqlalchemy.ext.prochash import proc_hash

class OverrideAttributesTest(PersistTest):
    def setUpAll(self):
        global metadata, Table1, Table2, mp
        metadata = BoundMetaData(testbase.db)
        table1 = Table('table1', metadata,
            Column('id', Integer, primary_key=True),
            Column('name', String(30))
            )
        table2 = Table('table2', metadata,
            Column('id', Integer, primary_key=True),
            Column('table1id', Integer, ForeignKey('table1.id')),
            Column('name', String(30))
            )
        class Table1(object):
            pass
        class Table2(object):
            pass
        mp = mapper(Table1, table1, properties={'table2s':relation(mapper(Table2, table2))})
        metadata.create_all()
    def tearDownAll(self):
        metadata.drop_all()

    def test_proc_hash(self):
        session = create_session()
        t1 = Table1()

        # update an attribute
        proc_hash(t1, {'name':'test1'}, mp, session)
        assert t1.name == 'test1'

        # check attributes non included are not touched
        proc_hash(t1, {}, mp, session)
        assert t1.name == 'test1'

        # create a related table
        proc_hash(t1, {'table2s':[{'name':'test2'}]}, mp, session)
        assert len(t1.table2s) == 1
        t2 = t1.table2s[0]
        assert t2.name == 'test2'

        # update an attribute on a related table
        session.flush()
        proc_hash(t1, {'table2s':[{'id':t2.id, 'name':'test3'}]}, mp, session)
        assert t2.name == 'test3'

        # try an update with an invalid id
        try:
            proc_hash(t1, {'table2s':[{'id':t2.id+1, 'name':'test3'}]}, mp, session)
            assert False
        except exceptions.ArgumentError:
            pass

        # delete the related table
        proc_hash(t1, {'table2s':[]}, mp, session)
        session.flush()
        session.refresh(t1)
        assert len(t1.table2s) == 0

if __name__ == '__main__':
    testbase.main()
