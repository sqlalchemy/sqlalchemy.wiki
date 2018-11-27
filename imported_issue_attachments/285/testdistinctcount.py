from testbase import PersistTest
import testbase
from sqlalchemy import *
from sqlalchemy.databases import sqlite, postgres, mysql, oracle
import unittest, re

metadata = MetaData()
table1 = table('mytable', metadata,
    column('myid'),
    column('name'),
    column('description'),
)


class SelectTest(PersistTest):
    def setUpAll(self):
        global table1, table2
        metadata = BoundMetaData(testbase.db)
        table1 = Table('Table1', metadata,
            Column('id', Integer, primary_key=True),
            )
        table2 = Table('Table2', metadata,
            Column('t1id', Integer, ForeignKey("Table1.id"), primary_key=True),
            Column('num', Integer, primary_key=True),
            )
        table1.create()
        table2.create()
    
    def setUp(self):
        table1.insert().execute({'id':1},{'id':2},{'id':3},{'id':4})
        table2.insert().execute({'num':1,'t1id':1},{'num':2,'t1id':1},{'num':3,'t1id':1},{'num':4,'t1id':2},{'num':5,'t1id':2},{'num':6,'t1id':3})
    
    def tearDown(self):
        table1.delete().execute()
        table2.delete().execute()
        
    def tearDownAll(self):
        table1.drop()
        table2.drop()


    def testdistinctselect(self):
	res = list(table1.select().execute())
	self.assertEqual(len(res), 4, 'Incorrect number of expected results')
	res = list(table1.select(and_(table1.c.id==table2.c.t1id,table2.c.t1id==1)).execute())
	print "eeee", res
	self.assertEqual(len(res), 3, 'Incorrect number of expected results')
	res = list(table1.select(and_(table1.c.id==table2.c.t1id,table2.c.t1id==1), distinct=True).execute())
	self.assertEqual(len(res), 1, 'Incorrect number of expected results')

    def testdistinctcount(self):
	res = list(table1.count().execute())[0][0]
	self.assertEqual(res, 4, 'Incorrect number of expected results')
	res = list(table1.count(and_(table1.c.id==table2.c.t1id,table2.c.t1id==1)).execute())[0][0]
	self.assertEqual(res, 3, 'Incorrect number of expected results')
	res = list(table1.count(and_(table1.c.id==table2.c.t1id,table2.c.t1id==1), distinct=True).execute())[0][0]
	self.assertEqual(res, 1, 'Incorrect number of expected results')
        
if __name__ == "__main__":
    testbase.main()
