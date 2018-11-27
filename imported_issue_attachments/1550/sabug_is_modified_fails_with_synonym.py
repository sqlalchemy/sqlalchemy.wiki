from sqlalchemy import MetaData
from sqlalchemy.schema import Table, Column
from sqlalchemy.types import String, Integer
from sqlalchemy.orm import mapper, object_session, synonym, sessionmaker

metadata = MetaData()
metadata.bind = 'sqlite:///:memory:'

t = Table('test', metadata,
    Column('id', Integer, autoincrement=True, primary_key=True),
    Column('status', String(20)),
)
t.create()

class Test(object):
    def get_status(self):
        return self._status
    def set_status(self, value):
        self._status = value
    status = property(get_status, set_status)

mapper(Test, t, properties = {
    'status': synonym('_status', map_column=True)
})

Session = sessionmaker(autoflush=True, transactional=True)

DBSession = Session()

instance = Test()
DBSession.add(instance)


print object_session(instance).is_modified(instance, include_collections=False)
