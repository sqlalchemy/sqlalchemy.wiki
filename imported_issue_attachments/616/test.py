from sqlalchemy import *

metadata = BoundMetaData('sqlite:///:memory:')
metadata.engine.echo=True

test_table = Table('test',metadata, Column('col1',Integer,primary_key=True))
child_table = Table('child_table',metadata,
Column('ch_col1',Integer,primary_key=True),
Column('test_id', Integer, ForeignKey('test.col1'))
)

child_with_repr_table = Table('child_with_repr_table',metadata,
Column('ch_col1',Integer,primary_key=True),
Column('test_id', Integer, ForeignKey('test.col1'))
)


test_table.create()
child_table.create()
child_with_repr_table.create()

class TestObj(object):
    pass
class ChildObj(object):
    pass
class ChildWithReprObj(object):
    def __repr__(self):
        print 'Crash the sqlalchemy now! =)'

mapper(ChildObj,child_table)
mapper(ChildWithReprObj,child_table)
mapper(TestObj,test_table,properties={'childs':relation(ChildObj),'childs_with_repr':relation(ChildWithReprObj)})

session = create_session()

tt1 = TestObj()
tt1.col1 = 1
child = ChildObj()
child.ch_col1=66
child_with_repr = ChildWithReprObj()
child_with_repr.ch_col1 = 22
tt1.childs.append(child)
tt1.childs_with_repr.append(child_with_repr)
session.save(tt1)
session.flush()
print '=========== goes fine ==============='
print tt1.childs
print '========== ooops! ===================='
print tt1.childs_with_repr
