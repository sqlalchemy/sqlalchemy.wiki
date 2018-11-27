from sqlalchemy import *
from sqlalchemy.orm import *

uri = 'sqlite:///:memory:'
engine = engine = create_engine(uri, echo=True)
metadata = MetaData(bind=engine)


ta = Table('A', metadata,
        Column('id', Integer, primary_key=True),
        Column('a', Integer),
    )

tr = Table('R', metadata,
        Column('a1fk', Integer, ForeignKey('A.id')),
        Column('a2fk', Integer, ForeignKey('A.id')),
        PrimaryKeyConstraint('a1fk','a2fk'),
    )

metadata.drop_all(engine, checkfirst=True)
metadata.create_all(engine, checkfirst=True)


class A(object):
    def __init__(self, a=1):
        self.a = a

mapper(A, ta, properties={
    'a': ta.c.a,
    'mult': relationship(A, secondary=tr, lazy=True, uselist=True,
                         primaryjoin=ta.c.id==tr.c.a1fk,
                         secondaryjoin=ta.c.id==tr.c.a2fk,
                         backref=backref('single', lazy=True, uselist=False)
                         )
})


Session = sessionmaker(bind=engine)
session = s = Session()

a1 = A(1) ; session.add(a1)
a2 = A(2) ; session.add(a2)
a3 = A(3) ; session.add(a3)

# we can use the 'single' relation to set a value
a2.single = a3
session.commit()

# we can use the 'mult' relation to set some values
a1.mult = [a2,a3]
session.commit()

# but we cannot use the 'single' priority to reset the value
a2.single = None
session.commit()
#
#Traceback (most recent call last):
#  File "saerror.py", line 56, in <module>
#    session.commit()
#  File "packages\sqlalchemy\orm\session.py", line 720, in commit
#    self.transaction.commit()
#  File "packages\sqlalchemy\orm\session.py", line 353, in commit
#    self._prepare_impl()
#  File "packages\sqlalchemy\orm\session.py", line 333, in _prepare_impl
#    self.session.flush()
#  File "packages\sqlalchemy\orm\session.py", line 1817, in flush
#    self._flush(objects)
#  File "packages\sqlalchemy\orm\session.py", line 1935, in _flush
#    transaction.rollback(_capture_exception=True)
#  File "packages\sqlalchemy\util\langhelpers.py", line 58, in __exit__
#    compat.reraise(exc_type, exc_value, exc_tb)
#  File "packages\sqlalchemy\orm\session.py", line 1899, in _flush
#    flush_context.execute()
#  File "packages\sqlalchemy\orm\unitofwork.py", line 372, in execute
#    rec.execute(self)
#  File "packages\sqlalchemy\orm\unitofwork.py", line 481, in execute
#    self.dependency_processor.process_saves(uow, states)
#  File "packages\sqlalchemy\orm\dependency.py", line 1044, in process_saves
#    False, uowcommit, "add"):
#  File "packages\sqlalchemy\orm\dependency.py", line 1146, in _synchronize
#    self.prop.secondary_synchronize_pairs)
#  File "packages\sqlalchemy\orm\sync.py", line 78, in populate_dict
#    source, source.dict, l)
#AttributeError: 'NoneType' object has no attribute 'dict'
