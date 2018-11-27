from sqlalchemy import *
from sqlalchemy.orm import *

metadata = MetaData()

group_table = Table('groups', metadata,
    Column('name', String(20), primary_key=True)
)

item_table = Table('items', metadata,
    Column('name', String(20), primary_key=True),
    Column('descr', String(15))
)

group_items_table = Table('group_items', metadata,
    Column('group_name', String(20), ForeignKey('groups.name')),
    Column('item_name', String(20), ForeignKey('items.name'))
)

metadata.bind = 'sqlite:///'
metadata.create_all()

class Group(object):
    pass

class Item(object):
    pass

before_update_called = 0
after_update_called  = 0

class UpdateExtension(MapperExtension):
    def before_update(self, *args, **kwargs):
        global before_update_called
        print "Before Update"
        before_update_called += 1
        return EXT_PASS

    def after_update(self, *args, **kwargs):
        global after_update_called
        print "After Update"
        after_update_called += 1
        return EXT_PASS

m1 = mapper(Group, group_table)
m2 = mapper(Item, item_table, extension=UpdateExtension(),
            properties={
                'groups': relation(Group, secondary=group_items_table)
            })

session = create_session()
metadata.bind.echo = True

i = Item()
i.name = 'i1'

g = Group()
g.name = 'g1'

session.save(i)
session.save(g)
session.flush()

# try with a simple column
i.descr = 'test'

session.flush()

assert before_update_called == 1
assert after_update_called == 1

# try with the relationship
i.groups.append(g)

session.flush()

assert before_update_called == 2
assert after_update_called == 2

