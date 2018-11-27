from sqlalchemy import *
from sqlalchemy.ext.assignmapper import assign_mapper

import sqlalchemy
from sqlalchemy.ext import activemapper, sessioncontext

engine = None

def create_engine():
    global engine
    engine = sqlalchemy.create_engine('sqlite://')
    metadata.connect(engine)

def create_session():
    return sqlalchemy.create_session(bind_to=engine)

metadata = activemapper.metadata
create_engine()
session = activemapper.Objectstore(create_session)
activemapper.objectstore = session
    
##########################################################################
# Classes
##########################################################################

class OrderState(object): pass
class ValidStateTransition(object): pass

##########################################################################
# Tables
##########################################################################

order_state_table = Table(
    'order_state', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', Unicode(20)))

valid_state_transition_table = Table(
    'valid_state_transition', metadata,
    Column('id', Integer, primary_key=True),
    Column('src_id', Integer, ForeignKey('order_state.id'), nullable=False),
    Column('dst_id', Integer, ForeignKey('order_state.id'), nullable=False))

##########################################################################
# Mappings
##########################################################################

assign_mapper(session.context, OrderState, order_state_table, properties=dict(
    src=relation(ValidStateTransition,
                 backref="dst",
                 primaryjoin=order_state_table.c.id==valid_state_transition_table.c.dst_id),
    dst=relation(ValidStateTransition, 
                 backref="src",
                 primaryjoin=order_state_table.c.id==valid_state_transition_table.c.src_id)))

assign_mapper(session.context, ValidStateTransition, valid_state_transition_table)

##########################################################################
# Main code
##########################################################################

import sys

for t in metadata.tables.values():
    t.create()

state1 = OrderState(label='', name='CREATED')
state2 = OrderState(label='', name='REVIEW')
    
ValidStateTransition(src=state1, dst=state2)
ValidStateTransition(src=state2, dst=state1)

session.flush()
session.clear()

# The objects are there...
print 'order states: %s' % OrderState.select()
print ' state transitions: %s' % ValidStateTransition.select()

# Refresh the objects to be sure
state1 = OrderState.get(1)
print state1
state2 = OrderState.get(2)
print state2

# Both these calls should give the same result, right?
print 'query by ID: %s' % ValidStateTransition.get_by(src_id=state1.id, dst_id=state2.id)

print 'query by object: %s' % ValidStateTransition.get_by(src=state1, dst=state2)



