from testbase import PersistTest
import testbase

from sqlalchemy import *
from sqlalchemy.mapping.sresults import SelectResults


class Foo(object):
    pass

    
class SelectResultsTest(PersistTest):
    def setUpAll(self):
        global foo
        foo = Table('foo', testbase.db,
                    Column('id', Integer, primary_key=True),
                    Column('bar', Integer))
        
        assign_mapper(Foo, foo)
        foo.create()
        for i in range(100):
            Foo(bar=i)
        objectstore.commit()
    
    def setUp(self):
        self.orig = Foo.select()
        self.res = SelectResults(Foo.mapper)
        
    def tearDownAll(self):
        global foo
        foo.drop()
        
    def test_slice(self):
        assert self.res[1] == self.orig[1]
        assert list(self.res[10:20]) == self.orig[10:20]
        assert list(self.res[10:]) == self.orig[10:]
        assert list(self.res[:10]) == self.orig[:10]
        assert list(self.res[:10]) == self.orig[:10]
        assert list(self.res[10:40:3]) == self.orig[10:40:3]
        assert list(self.res[-5:]) == self.orig[-5:]

    def test_aggregate(self):
        assert self.res.count() == 100
        assert self.res.filter(foo.c.bar<30).min(foo.c.bar) == 0
        assert self.res.filter(foo.c.bar<30).max(foo.c.bar) == 29
        assert self.res.filter(foo.c.bar<30).sum(foo.c.bar) == 435
        assert self.res.filter(foo.c.bar<30).avg(foo.c.bar) == 14.5

    def test_filter(self):
        assert self.res.count() == 100
        assert self.res.filter(Foo.c.bar < 30).count() == 30
        res2 = self.res.filter(Foo.c.bar < 30).filter(Foo.c.bar > 10)
        assert res2.count() == 19
        
    def test_order_by(self):
        assert self.res.order_by([Foo.c.bar])[0].bar == 0
        assert self.res.order_by([desc(Foo.c.bar)])[0].bar == 99

    def test_offset(self):
        assert list(self.res.order_by([Foo.c.bar]).offset(10))[0].bar == 10
        
    def test_offset(self):
        assert len(list(self.res.limit(10))) == 10


if __name__ == "__main__":
    testbase.main()        
