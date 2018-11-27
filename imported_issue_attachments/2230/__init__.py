from sqlalchemy.sql.expression import UpdateBase, ClauseElement, Executable,\
    select
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.schema import Table, MetaData, Column, Sequence

from sqlalchemy.types import Integer
from sqlalchemy import create_engine

import unittest
from unittest import TestCase
from sqlalchemy.sql.functions import count

class InsertFromSelect(Executable, ClauseElement):
    def __init__(self, table, select):
        self.table = table
        self.select = select

@compiles(InsertFromSelect)
def visit_insert_from_select(element, compiler, **kw):
    return "INSERT INTO %s %s" % (
        compiler.process(element.table, asfrom=True),
        compiler.process(element.select)
    )


class InsertFromSelectGood(UpdateBase):

    def __init__(self, table, select):
        self.table = table
        self.select = select

@compiles(InsertFromSelectGood)
def visit_insert_from_select_good(element, compiler, **kw):
    return "INSERT INTO %s %s" % (
        compiler.process(element.table, asfrom=True),
        compiler.process(element.select),
    )
    
    
class Test(TestCase):
    
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:", echo=True)
        self.testvalues = [1, 3, 5, 100]
        
        self.metadata = MetaData()
        
        self.t1 = Table("test", self.metadata
                   ,    Column("id", Integer)
                   ,    Column("x", Integer)
                   )
        
        self.t2 = Table("test2", self.metadata
                   ,    Column("id", Integer, Sequence("user_id_seq"), primary_key=True)
                   ,    Column("x", Integer)
                   )
        
        self.metadata.create_all(self.engine)
        
        #setup initial data in t2
        self.engine.execute(self.t2.insert(), [{"x" : val} for val in self.testvalues])
        
        #sanity check that we have rows...
        self._assert_rowcount_per_table(self.t2, len(self.testvalues))

    def tearDown(self):
        pass
    
    def testInsertFromSelect(self):
        insert = InsertFromSelect(self.t1, select([self.t2]).where(self.t2.c.x>5))
        self.engine.execute(insert)
        
        #we should have 1 row over 5
        self._assert_rowcount_per_table(self.t1, 1)

    def testInsertFromSelectGood(self):
        insert = InsertFromSelectGood(self.t1, select([self.t2]).where(self.t2.c.x>5))
        self.engine.execute(insert)
        
        #we should have 1 row over 5
        self._assert_rowcount_per_table(self.t1, 1)

    
    def _assert_rows_per_table(self, table):
        result = self.engine.execute(table.select(count()))
        
        self.assert_(result[0] > 0, "Rows should exist!")
        

    def _assert_rowcount_per_table(self, table, rowcount):
        result = self.engine.execute(select([count("*")], from_obj=[table]))
        
        res = result.fetchone()[0]
        self.assert_(res == rowcount, "Row count should be %d, but was %d!" % (rowcount, res))
        
        
    
if __name__ == "__main__":

    unittest.main()
    