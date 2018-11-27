from sqlalchemy import *
import cPickle as pickle
#import pickle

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
    #thing=relation(Thing),
))
thing_mapper=mapper(Thing,thing_table,properties=dict(
    items=relation(Item),
))

i=Item()
t=Thing()
# If the line below is removed, pickle works fine
t.items.append(i)
#i.thing=t

# This line's ok
p=pickle.dumps(i)
# This one breaks
p=pickle.dumps(t)
