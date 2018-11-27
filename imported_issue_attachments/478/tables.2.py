from sqlalchemy import *
from sqlalchemy.ext.sessioncontext import SessionContext
from sqlalchemy.ext.assignmapper import assign_mapper
from sqlalchemy.exceptions import InvalidRequestError,SQLError
metadata = BoundMetaData('postgres://justin@/inventory_test')
ctx = SessionContext(create_session)

#stdlib stuff
import operator
import datetime
now = datetime.datetime.today
import os, glob
import re

#local stuff

class IntegrityError(Exception):
    pass

def transaction(c):
    def decorator(func):
        def newfunc(*args, **kwargs):
            t = c.current.create_transaction()
            try :
                ret = func(*args, **kwargs)
                c.current.flush()
                t.commit()
                return ret
            except:
                t.rollback()
                raise
        return newfunc
    return decorator



#FIXME

building = Table('building', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String(100),nullable=False),
    Column('shortname', String(50),nullable=False),
)

room = Table('room', metadata,
    Column('id', Integer, primary_key=True),
    Column('building_id', Integer, ForeignKey("building.id")),
    Column('parent_room_id', Integer, ForeignKey("room.id")),
    Column('number', String(20),nullable=False),
    Column('name', String(50)),
    UniqueConstraint('building_id', 'number'),
)


jack = Table('jack', metadata, 
    Column('id', Integer, primary_key=True),
    Column('room_id', Integer, ForeignKey("room.id")),
    #Column('closet_id', Integer, ForeignKey("closet.id")),
    Column('number', String(50),nullable=False),
    Column('status', String(20), default="Disconnected"),
    Column('subroom', String(5)),
)

jackhistory = Table('jack_history', metadata,
    Column('id', Integer, primary_key=True),
    Column('jack_id', Integer, ForeignKey("jack.id")),
    #Column('port_id', Integer, ForeignKey("port.id")),
    #Column('user_id', Integer, ForeignKey("users.id")),
    Column('type', String(30),nullable=False),
    Column('added', DateTime),
    Column('completed', DateTime),
    Column('note', String),
    Column('approved', Boolean)
    
)

class Building(object):

    def __init__(self, name=None, shortname=None):
        self.name = name
        self.shortname = shortname

    def __repr__(self):
        return "{Building %s - %s}" % (self.id, self.name)

    def get_room_by_number(self, number):
        """Find the room with number "number" that is in this building"""
        try :
            return Room.selectone(and_(Room.c.building_id==self.id, Room.c.number==number))
        except InvalidRequestError:
            return None

    @transaction(ctx)
    def add_room(self, number, name=None, parent_room=None):
        number = number.strip()

        r = self.get_room_by_number(number)
        if r:
            return r
        r = Room(number=number, name=name, parent_room=parent_room)
        r.building=self
        self.expire()
        return r

    def find_jack(self, number):
        crit = []

        number = number.upper().replace("-", "")
        crit.append(func.replace(Jack.c.number, '-', '') == number)
        crit.append(Jack.c.room_id == Room.c.id)
        crit.append(Room.c.building_id == self.id)
        try :
            return Jack.selectone(and_(*crit))
        except InvalidRequestError:
            return None

class Room(object):
    def __repr__(self):
        return "{Room %s - %s}" % (self.id, self.number)

    def __init__(self, number=None, parent_room=None, name=None):
        self.number = number
        self.name = name
        self.parent_room = parent_room

    @transaction(ctx)
    def add_jack(self, number):
        j = Jack.add(number, room=self)
        return j

class Jack(object):
    def __repr__(self):
        return "{Jack %s - %s}" % (self.id, self.number)

    def __init__(self, subroom=None, number=None, status=None):
        self.subroom = subroom
        self.number = number
        self.status = status

    @transaction(ctx)
    def add(self, number, room=None):
        number = number.strip()
    
        if room is None:
            raise RuntimeError("Both room and closet can not be None")
        r = room 
        number = number.upper()

        j = r.building.find_jack(number)
        if j:
            raise IntegrityError("Jack %s already exists in %s" % (number, r.building.name))
        j = Jack(number=number)
        j.status = 'disconnected'

        j.room = room
        j.add_history('added', completed=True)

        #this will raise an assertion if 2 are found, and roll back the transaction
        j = r.building.find_jack(number)
        return j
    add = classmethod(add)


    @transaction(ctx)
    def add_history(self, type, port=None, completed=False,note=None):
        if completed:
            completed = now()
        else :
            completed = None
        history = JackHistory(type=type, completed=completed, note=note)
        history.port = port
        history.jack = self
        #self.history.append(history)
        return history


    @transaction(ctx)
    def change_room(self, room):
        if self.room.building != room.building:
            return
        if not room:
            return
        if self.room is room:
            return

        note = "Jack %s moved from room %s to room %s" % (self.number, self.room.number, room.number)

        self.room = room
        ctx.current.flush()
        
        h = self.add_history(type='change_room', completed=True,note=note)
        return h

class JackHistory(object):

    def __init__(self, user=None, type=None, added=None, completed=None,note=None):
        if completed:
            completed = now()
        else :
            completed = None

        self.user = user
        self.type = type
        self.added= now()
        self.completed = completed
        self.note = note

assign_mapper(ctx, JackHistory, jackhistory, order_by=[jackhistory.c.added], properties = {
})

assign_mapper(ctx, Jack, jack, order_by=[jack.c.number],properties = {
    'history': relation(JackHistory, backref='jack', order_by=[jackhistory.c.added]),
}) 

assign_mapper(ctx, Room, room, order_by=[room.c.number], properties = {
    'subrooms': relation(Room, backref=backref("parent_room", remote_side=[room.c.id])),
    'jacks':  relation(Jack, backref='room'),
})

assign_mapper(ctx, Building, building, properties = {
    'rooms':relation(Room, lazy=True, primaryjoin=and_(building.c.id==room.c.building_id, room.c.parent_room_id==None)),
    'all_rooms': relation(Room, backref='building', lazy=True),
})

objects = dict(building=Building, room=Room, jack=Jack)

metadata.create_all()

__all__ = ['Building','Room','Jack','JackHistory','IntegrityError','SQLError', 'ctx']
