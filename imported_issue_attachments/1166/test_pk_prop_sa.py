from sqlalchemy import *
from sqlalchemy.orm import *

metadata = MetaData('sqlite:///')

class Thing(object):
    def _get_name(self):
        return self._name

    def _set_name(self, name):
        self._name = name

    name = property(_get_name, _set_name)

thing_table = Table('thing', metadata,
    Column('name', Unicode, primary_key=True)
)

# works
#mapper(Thing, thing_table, properties={
#    '_name': thing_table.c.name,
#})
# fails
m = mapper(Thing, thing_table)
m.add_property('_name', thing_table.c.name)

