from testbase import PersistTest
import testbase

from sqlalchemy import *

from sqlalchemy.ext.selectresults import SelectResultsExt

class Obj1(object):
    pass
class Obj2(object):
    pass

class SelectResultsTest(PersistTest):
    def setUpAll(self):
        self.install_threadlocal()
        global table1, table2
        table1 = Table('Table1', testbase.db,
            Column('id', Integer, primary_key=True),
            )
        table2 = Table('Table2', testbase.db,
            Column('t1id', Integer, ForeignKey("Table1.id"), primary_key=True),
            Column('num', Integer, primary_key=True),
            )
        assign_mapper(Obj1, table1, extension=SelectResultsExt())
        assign_mapper(Obj2, table2, extension=SelectResultsExt())
        table1.create()
        table2.create()
	table1.insert().execute({'id':1},{'id':2},{'id':3},{'id':4})
        table2.insert().execute({'num':1,'t1id':1},{'num':2,'t1id':1},{'num':3,'t1id':1},{'num':4,'t1id':2},{'num':5,'t1id':2},{'num':6,'t1id':3})
#        for i in range(1, 5):
#            Obj1(id=i)
#        for i in range(1, 7):
#            Obj2(num=i, t1id=4)
#        objectstore.flush()
    
    def setUp(self):
        self.query = Obj1.mapper.query()
        #self.orig = self.query.select_whereclause()
        #self.res = self.query.select()
        
    def tearDownAll(self):
        global table1, table2
        table1.drop()
        table2.drop()
        self.uninstall_threadlocal()
    
    def test_distinctcount(self):
        res = self.query.select()
        assert res.count() == 4
        res = self.query.select(and_(table1.c.id==table2.c.t1id,table2.c.t1id==1))
        assert res.count() == 3
        res = self.query.select(and_(table1.c.id==table2.c.t1id,table2.c.t1id==1), distinct=True)
        self.assertEqual(res.count(), 1)
        

if __name__ == "__main__":
    testbase.main()        
