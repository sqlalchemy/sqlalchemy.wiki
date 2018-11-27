import unittest

import sqlalchemy
from sqlalchemy.ext.sqlsoup import SqlSoup

class Test(unittest.TestCase):

  def setUp(self):
    self.db = SqlSoup('sqlite:///:memory:')
    self.db.bind.execute("create table foo (id integer primary key)")
    self.db.bind.execute("insert into foo (id) values (1)")
    self.db.bind.execute("create table bar (id integer primary key)")
    self.db.bind.execute("""
      create table m2m (
        foo_id integer,
        bar_id integer,
        foreign key (foo_id) references foo(id),
        foreign key (bar_id) references bar(id),
        primary key (foo_id, bar_id)
      )
    """)
    self.db.foo.relate('bars', self.db.bar, secondary=self.db.m2m._table)


  def test_01_failing_on_sa66(self):
    b = self.db.bar()
    self.db.foo.first().bars.append(b)
    self.assertEqual(1, self.db.foo.count())
    self.assertEqual(1, self.db.bar.count())
    self.assertEqual(1, self.db.m2m.count())
    

  def test_01_working(self):
    b = self.db.bar()
    f = self.db.foo.first()
    f.bars.append(b)
    self.assertEqual(1, self.db.foo.count())
    self.assertEqual(1, self.db.bar.count())
    self.assertEqual(1, self.db.m2m.count())
    

if __name__=='__main__':
  print 'sqlalchemy.version:', sqlalchemy.__version__
  unittest.main()
