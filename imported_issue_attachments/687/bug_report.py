import unittest

from elixir import *
from elixir.entity import Entity
from elixir.fields import has_field
from elixir.relationships import *

class Foo(Entity):
  has_field("this", Integer)
  has_field("that", Float)
  has_field("the_other", Unicode)
  has_and_belongs_to_many("bars1", of_kind="Bar", inverse="foos1")
  has_and_belongs_to_many("bars2", of_kind="Bar", inverse="foos2")

class Bar(Entity):
  has_field("mimsy", Unicode)
  has_field("borogoves", Integer)
  has_field("gyre", Float)
  has_field("gimbel", Boolean)
  has_and_belongs_to_many("foos1", of_kind="Foo")
  has_and_belongs_to_many("foos2", of_kind="Foo")

class TestResetJointpoint(unittest.TestCase):
  def setUp(self):
    metadata.connect("sqlite://")
    metadata.engine.echo = True
    create_all()
    bar1 = Bar(mimsy = u"mimsy1", borogoves = 1, gyre = 1.111, gimbel = True)
    bar2 = Bar(mimsy = u"mimsy2", borogoves = 2, gyre = 2.222, gimbel = False)
    foo1 = Foo(this = 1, that = 1.111, the_other = u"the_other1")
    foo1.bars1 = [bar1]
    foo1.bars2 = [bar2]
    bar1.save()
    bar2.save()
    foo1.save()
    bar1.flush()
    bar2.flush()
    foo1.flush()

  def testresetjoinpoint(self):
    foo1 = Foo.selectone()
    self.assert_(foo1 is not None)
    self.assertEquals(foo1.this, 1)
    self.assertEquals(foo1.that, 1.111)
    self.assertEquals(foo1.the_other, u"the_other1")
    self.assertEquals(len(foo1.bars1), 1)
    self.assertEquals(len(foo1.bars2), 1)
    self.assertEquals(foo1.bars1[0].mimsy, u"mimsy1")
    self.assertEquals(foo1.bars1[0].borogoves, 1)
    self.assertEquals(foo1.bars1[0].gyre, 1.111)
    self.assertEquals(foo1.bars1[0].gimbel, True)
    self.assertEquals(foo1.bars2[0].mimsy, u"mimsy2")
    self.assertEquals(foo1.bars2[0].borogoves, 2)
    self.assertEquals(foo1.bars2[0].gyre, 2.222)
    self.assertEquals(foo1.bars2[0].gimbel, False)

    foo = Foo.query().join("bars1").filter_by(mimsy = u"mimsy1").selectone()
    self.assertEquals(foo.bars1[0].mimsy, foo1.bars1[0].mimsy)
    self.assertEquals(foo.bars1[0].borogoves, foo1.bars1[0].borogoves)
    self.assertEquals(foo.bars1[0].gyre, foo1.bars1[0].gyre)
    self.assertEquals(foo.bars1[0].gimbel, foo1.bars1[0].gimbel)
    self.assertEquals(foo.bars2[0].mimsy, foo1.bars2[0].mimsy)
    self.assertEquals(foo.bars2[0].borogoves, foo1.bars2[0].borogoves)
    self.assertEquals(foo.bars2[0].gyre, foo1.bars2[0].gyre)
    self.assertEquals(foo.bars2[0].gimbel, foo1.bars2[0].gimbel)

    foo = Foo.query().join("bars2").filter_by(mimsy = u"mimsy2").selectone()
    self.assertEquals(foo.bars1[0].mimsy, foo1.bars1[0].mimsy)
    self.assertEquals(foo.bars1[0].borogoves, foo1.bars1[0].borogoves)
    self.assertEquals(foo.bars1[0].gyre, foo1.bars1[0].gyre)
    self.assertEquals(foo.bars1[0].gimbel, foo1.bars1[0].gimbel)
    self.assertEquals(foo.bars2[0].mimsy, foo1.bars2[0].mimsy)
    self.assertEquals(foo.bars2[0].borogoves, foo1.bars2[0].borogoves)
    self.assertEquals(foo.bars2[0].gyre, foo1.bars2[0].gyre)
    self.assertEquals(foo.bars2[0].gimbel, foo1.bars2[0].gimbel)

    foos = Foo.query().join("bars1").filter_by(mimsy = u"mimsy1").reset_joinpoint().join("bars2").filter_by(mimsy = u"mimsy2").select()
    self.assertEquals(len(foos), 1)
    self.assertEquals(foos[0], foo1)

if __name__ == '__main__':
  unittest.main()
