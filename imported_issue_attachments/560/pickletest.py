#from testbase import PersistTest, AssertMixin
from sqlalchemy import *
#import testbase
#import pickleable
from sqlalchemy.orm.mapper import global_extensions
from sqlalchemy.orm import util as ormutil
from sqlalchemy.ext.sessioncontext import SessionContext
import sqlalchemy.ext.assignmapper as assignmapper
#from tables import *
#import tables
from datetime import datetime

class UnitOfWorkTest(object):
    def setUpAll(self):
        global ctx, assign_mapper
        ctx = SessionContext(create_session)
        def assign_mapper(*args, **kwargs):
            return assignmapper.assign_mapper(ctx, *args, **kwargs)
        global_extensions.append(ctx.mapper_extension)
    def tearDownAll(self):
        global_extensions.remove(ctx.mapper_extension)
    def tearDown(self):
        ctx.current.clear()
        clear_mappers()

class PickleTypeTest(UnitOfWorkTest):
    def setUpAll(self):
        UnitOfWorkTest.setUpAll(self)
        global metadata, table
        db = engine.create_engine('sqlite:///:memory:')
        metadata = MetaData(db)
        #metadata.engine.echo = True
        table = Table('pickletest', metadata,
            Column('id', Integer, primary_key=True),
            Column('data', PickleType),
            Column('date', DateTime, default=datetime.now, onupdate=datetime.now))
        table.create()
        
    def tearDownAll(self):
        table.drop()
        UnitOfWorkTest.tearDown(self)


    def testbasic(self):
        """test that types marked as MutableType get changes detected on them"""
        class Foo(object):pass
        mapper(Foo, table)
        f1 = Foo()
        f1.data = [12,34]
        ctx.current.flush()
        ctx.current.clear()

        f2 = ctx.current.query(Foo).get_by(id=1)
        # we did not change the data so there should not be any update...
        assert f2.date == f1.date

        date_f2 = f2.date # save the date...

        # now some more "complicated" data
        f2.data = [{'personne': {'nom': u'Smith', 'pers_id': 1, 'prenom': u'john', 'civilite': u'Mr', \
                    'int_3': False, 'int_2': False, 'int_1': u'23', 'VenSoir': True, 'str_1': u'Test', \
                    'SamMidi': False, 'str_2': u'chien', 'DimMidi': False, 'SamSoir': True, 'SamAcc': False}}]
        ctx.current.flush()
        ctx.current.clear()

        f3 = ctx.current.query(Foo).get_by(id=1)
        # we changed the data so there should be an update...
        assert f3.date > date_f2
        date_f3 = f3.date
        data_f3 = f3.data
        
        ctx.current.flush()
        ctx.current.clear()

        f4 = ctx.current.query(Foo).get_by(id=1)

        # we did not change the data so there should not be any update...
        assert f4.data == data_f3
        assert f4.date == date_f3, "%s %s" % (date_f3, f4.date)


if __name__ == "__main__":
    test = PickleTypeTest()
    test.setUpAll()
    test.testbasic()
    test.tearDownAll()


## if __name__ == "__main__":
##     testbase.main()        
