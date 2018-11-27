from sqlalchemy import *
from sqlalchemy.orm import *

metadata = MetaData()

item = Table('item', metadata,
    Column('id', Integer, primary_key=True),
    Column('title', String(128)))
#    Column('tag_name', ForeignKey('tag.name', onupdate="cascade"))

tag = Table('tag', metadata,
    Column('name', String(128), primary_key=True))

class Item(object):
    pass

class Tag(object):
    pass

sec = Table('tag_items__item_tags', metadata,
    Column('item_id', Integer, ForeignKey('item.id'), primary_key=True),
    Column('tag_name', String(128),
           ForeignKey('tag.name', onupdate="cascade"),
           primary_key=True))

mapper(Tag, tag)
mapper(Item, item, properties={
    'tags': relation(Tag, secondary=sec, collection_class=set,
                     backref=backref('items', passive_updates=False))
})

if __name__ == '__main__':
    metadata.bind = 'sqlite:///'
    metadata.bind.echo = True
    metadata.create_all()
    s = create_session()
    i1 = Item()
    i1.title = 'i1'
    t1 = Tag()
    t1.name = 't1'
    i1.tags = set([t1])
    s.save(i1)
    s.flush()

    # works
    t1.name = 't2'
    s.flush()
    assert len(sec.select(sec.c.tag_name == 't2').execute().fetchall()) == 1

    # fails, no update is issued on the secondary table
    s.clear()
    t = s.query(Tag).one()
    t.name = 't3'

    # uncomment to make it work
#    print t.items
    s.flush()
    assert len(sec.select(sec.c.tag_name == 't3').execute().fetchall()) == 1
