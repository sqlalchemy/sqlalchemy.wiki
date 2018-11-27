import contextlib, os, shutil, tempfile
from sqlalchemy import *
from sqlalchemy import orm
from sqlalchemy.ext.associationproxy import association_proxy

meta = MetaData()

def _primary_id(): return Column('id', Integer, primary_key=True)

# Only affects MySQL databases.  Supports transactions and foreign keys.
_MYSQL_ENGINE='InnoDB'

Table('sample', meta,
      _primary_id(),
      Column('index', Integer),
      mysql_engine=_MYSQL_ENGINE
      )

Table('status', meta,
      _primary_id(),
      Column('name', String(50), nullable=False, unique=True),
      mysql_engine=_MYSQL_ENGINE
      )

Table('sample__status', meta,
      Column('sample_id', Integer, ForeignKey('sample.id', ondelete='CASCADE'), nullable=False, index=True),
      Column('status_id', Integer, ForeignKey('status.id', ondelete='CASCADE'), nullable=False, index=True),
      Column('timepoint_hours', Float, index=True), # the nominal timepoint, e.g. 0 hrs, 24 hrs
      PrimaryKeyConstraint('sample_id', 'status_id', 'timepoint_hours'),
      mysql_engine=_MYSQL_ENGINE
      )

# If autocommit=False (the default), Django will leak database connections
# for (query-only) sessions that are not explicitly close()'d.
# With autocommit=True, session.begin() is required to get a transaction.
Session = orm.sessionmaker(autocommit=True, autoflush=True) # creates a *class* called Session

class _KwargsInit(object):
    def __init__(self, **kwargs):
        for k, v in kwargs.iteritems(): setattr(self, k, v)
class Sample(_KwargsInit): pass
class SampleStatus(_KwargsInit): pass
class Status(_KwargsInit): pass

orm.mapper(Sample, meta.tables['sample'], properties={
    'statuses': orm.relation(SampleStatus, collection_class=orm.collections.column_mapped_collection(meta.tables['sample__status'].c.timepoint_hours), cascade='all'),
    })
orm.mapper(SampleStatus, meta.tables['sample__status'], properties={
    'status': orm.relation(Status)
    })
orm.mapper(Status, meta.tables['status'])

class ImageDB(object):
    """Wrapper for a connection to an ImageDB database (engine object).
    """
    def __init__(self):
        self.db_url = 'sqlite://'
        self.engine = create_engine(self.db_url, echo=True)
        meta.create_all(bind=self.engine)
    def session(self):
        return Session(bind=self.engine)

if __name__ == "__main__":
    db = ImageDB()
    sess = db.session()
    sess.begin()
    sample = Sample(index=3)
    sess.add(sample)
    statusA = Status(name="A")
    sess.add(statusA)
    statusB = Status(name="B")
    sess.add(statusB)
    sess.commit()
    sess.begin()
    sample_status = SampleStatus(status=statusA, timepoint_hours=0)
    sample.statuses.set(sample_status)
    sess.commit()
    sess.begin()
    # Trying to commit this change kills things:
    sample_status.status = statusB
    sess.commit()

