#!/usr/bin/env python
from sqlalchemy import *
from sqlalchemy.orm import *

engine = create_engine('sqlite:///:memory:', echo=True)
metadata = MetaData()

class Habba(object):
    def __init__(self, id):
        self.id = id
        self._zwop = ''

    def _set_id(self, id):
        self._id = id
    def _get_id(self):
        return self._id
    id = property(_get_id, _set_id)

    def _set_zwop(self, zwop):
        self._zwop = zwop
    def _get_zwop(self):
        return self._zwop
    zwop = property(_get_zwop, _set_zwop)

habba_table = Table('habba', metadata,
        Column('id', String(20), primary_key=True, nullable=False),
        Column('zwop', Text)
        )

habba_mapper = mapper(Habba, habba_table,
        properties={
            'id' : synonym('_id', map_column=True),
            '_zwop' : deferred(habba_table.c.zwop),
            'zwop' : synonym('_zwop', map_column=True),
            }
        )


metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()


f = Habba('key')
f.zwop = 'value'
session.add(f)
session.commit()
del f

f = session.query(Habba).first()
print f.zwop
