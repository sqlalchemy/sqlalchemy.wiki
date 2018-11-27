import testbase
import pickle
from sqlalchemy import *

# Test class
class Thing(object):
    def __init__(self, **kwargs):
        for key, value in kwargs.iteritems():
            setattr(self, key, value)
    def __repr__(self):
        return "Thing #%s %s %s" % (self.thing_id, self.kind, self.name)

# Merge test
class MergeTest(testbase.PersistTest):
    def test_single_table(self):
        metadata = BoundMetaData(testbase.db)

        try:
            things = Table('things', metadata,
                           Column('thing_id', Integer, primary_key=True),
                           Column('name', String(50)),
                           Column('kind', String(50)))
            
            metadata.create_all()
            
            Thing.mapper = mapper(Thing, things)
            
            self.do_test()
        finally:
            clear_mappers()
            for t in metadata.table_iterator(reverse=True):
                t.delete().execute()
            metadata.drop_all()

    def test_multi_table(self):
        metadata = BoundMetaData(testbase.db)

        try:
            things = Table('things', metadata,
                           Column('thing_id', Integer, primary_key=True),
                           Column('name', String(50)))
            thing_kinds = Table('thing_kinds', metadata,
                                Column('thing_id', Integer,
                                       ForeignKey('things.thing_id'),
                                       primary_key=True),
                                Column('kind', String(50)))

            metadata.create_all()

            j = join(things, thing_kinds)
            
            Thing.mapper = mapper(Thing, j)

            self.do_test()
        finally:
            clear_mappers()
            for t in metadata.table_iterator(reverse=True):
                t.delete().execute()
            metadata.drop_all()
        
    def do_test(self):
        session = create_session()

        t = Thing(name='Bob', kind='Person')

        print t

        session.save(t)
        session.flush()
        
        pickledT = pickle.dumps(t)

        tid = t.thing_id

        t2 = pickle.loads(pickledT)

        assert t2.thing_id == tid and t2.name == 'Bob' and t2.kind == 'Person'
        
        t2 = session.merge(t2)

        assert t2 == t
        t2 = None
        t = None
        
        session.clear()

        t = session.merge(pickle.loads(pickledT))

        t2 = session.query(Thing).get_by(name='Bob')

        assert t2 == t

        session.clear()

        t = session.merge(pickle.loads(pickledT))

        assert t.thing_id == tid

        t.name='Jack'
        
        session.flush()
        session.clear()

        t = session.merge(pickle.loads(pickledT))

        assert t.name == 'Jack'

        session.clear()

if __name__ == "__main__":    
    testbase.main()
