from sqlalchemy import *
import cPickle as pickle

url='sqlite://'

engine = create_engine(url)
meta = BoundMetaData(engine)
item_table = Table('item_table',meta,
    Column('id',Integer,primary_key=True),
    Column('ref',Integer,ForeignKey('thing_table.id')),
)
thing_table = Table('thing_table',meta,
    Column('id',Integer,primary_key=True),
)
meta.create_all()

class Item(object):
    pass
class Thing(object):
    pass

item_mapper=mapper(Item,item_table,properties=dict(
    thing=relation(Thing),
))
thing_mapper=mapper(Thing,thing_table,properties=dict(
))

sess=create_session(bind_to=engine)
engine.echo=True

i=Item()
j=Thing()
# If the line below is removed, pickle works fine
i.thing=j

# Either statement below breaks
p=pickle.dumps(i)
p=pickle.dumps(j)
