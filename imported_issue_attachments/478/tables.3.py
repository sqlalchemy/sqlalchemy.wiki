from sqlalchemy import *
from sqlalchemy.ext.sessioncontext import SessionContext
from sqlalchemy.ext.assignmapper import assign_mapper
from sqlalchemy.exceptions import InvalidRequestError,SQLError
metadata = BoundMetaData('postgres://justin@/inventory_test')
#metadata.engine.echo = True
ctx = SessionContext(create_session)

#stdlib stuff
import os

room = Table('room', metadata,
    Column('id', Integer, primary_key=True),
    Column('number', String(20),nullable=False),
)


jack = Table('jack', metadata, 
    Column('id', Integer, primary_key=True),
    Column('room_id', Integer, ForeignKey("room.id")),
    Column('number', String(50),nullable=False),
)

class Room(object):
    def __repr__(self):
        return "{Room %s - %s}" % (self.id, self.number)

    def __init__(self, number=None):
        self.number = number

    def add_jack(self, number):
        j = Jack.add(number, room=self)
        return j

class Jack(object):
    def __repr__(self):
        return "{Jack %s - %s}" % (self.id, self.number)

    def __init__(self, number=None):
        self.number = number

    def add(self, number, room):
        number = number.strip()
        number = number.upper()
        j = Jack(number=number)
        j.room = room
        ctx.current.flush()
        return j
    add = classmethod(add)

    def change_room(self, room):
        if not room:
            return
        if self.room is room:
            return

        self.room = room
        ctx.current.flush()

assign_mapper(ctx, Jack, jack, order_by=[jack.c.number])
assign_mapper(ctx, Room, room, properties = {
    'jacks':  relation(Jack, backref='room'),
})
metadata.create_all()
__all__ = ['Room','Jack','SQLError', 'ctx']
