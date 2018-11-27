from sqlalchemy import *
from sqlalchemy.ext.sessioncontext import SessionContext
from sqlalchemy.ext.assignmapper import assign_mapper
from sqlalchemy.exceptions import InvalidRequestError,SQLError
metadata = BoundMetaData('postgres://justin@/inventory_test')
import os
ctx = SessionContext(create_session)

#stdlib stuff
import operator
import sha
import datetime
now = datetime.datetime.today
import os, glob
import cStringIO
import socket #for sorting ips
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

role = Table('role', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String(50)),
    Column('description', String(100)),
)

user = Table('users', metadata,
    Column('id', Integer, primary_key=True),
    Column('userid', String(30)),
    Column('fname', String(50)),
    Column('lname', String(50)),
    Column('email', String(100)),
    Column('password', String(40)), #not used
    Column('active', Boolean)
)

role_users = Table('role_users', metadata,
    Column('role_id', Integer, ForeignKey("role.id")),
    Column('users_id', Integer, ForeignKey("users.id"))
)


note = Table('note', metadata,
    Column('id', Integer, primary_key=True),
    Column('user_id', Integer, ForeignKey("users.id")),
    Column('subject', String(50)),
    Column('comment', String()),
    Column('time', DateTime),
    Column('object_id', Integer), #, ForeignKey("xxxxx.id")),
    Column('type', String(50)),
)

campus = Table('campus', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String(100),nullable=False, unique=True),
    Column('address', String()),
    Column('lat', Integer),
    Column('lng', Integer),
)

building = Table('building', metadata,
    Column('id', Integer, primary_key=True),
    Column('campus_id', Integer, ForeignKey("campus.id")),
    Column('name', String(100),nullable=False),
    Column('shortname', String(50),nullable=False),
    Column('dorm', Boolean),
    Column('lat', Integer),
    Column('lng', Integer),
    UniqueConstraint('campus_id', 'name'),
)


room = Table('room', metadata,
    Column('id', Integer, primary_key=True),
    Column('building_id', Integer, ForeignKey("building.id")),
    Column('parent_room_id', Integer, ForeignKey("room.id")),
    Column('number', String(20),nullable=False),
    Column('name', String(50)),
    UniqueConstraint('building_id', 'number'),
)

closet = Table('closet', metadata,
    Column('id', Integer, primary_key=True),
    Column('room_id', Integer, ForeignKey("room.id")),
    Column('name', String(100),nullable=False),
    Column('howto_find', String()),
    Column('subroom', String(5)),
)


jack = Table('jack', metadata, 
    Column('id', Integer, primary_key=True),
    Column('room_id', Integer, ForeignKey("room.id")),
    Column('closet_id', Integer, ForeignKey("closet.id")),
    Column('number', String(50),nullable=False),
    Column('status', String(20), default="Disconnected"),
    Column('subroom', String(5)),
)

jackhistory = Table('jack_history', metadata,
    Column('id', Integer, primary_key=True),
    Column('jack_id', Integer, ForeignKey("jack.id")),
    #Column('port_id', Integer, ForeignKey("port.id")),
    Column('user_id', Integer, ForeignKey("users.id")),
    Column('type', String(30),nullable=False),
    Column('added', DateTime),
    Column('completed', DateTime),
    Column('note', String),
    Column('approved', Boolean)
    
)


#building_with_counts = select([building, 
#    func.count(jack.id).label('numjacks')],
#    and_(building.c.id==room.c.building_id,room.c.id==jack.c.room_id),
#    group_by=[c for c in building.c]
#).alias('building_with_counts')

    
class Note(object):
    def __repr__(self):
        return "{Note %s for %s %d - %s}" % (self.id, self.type, self.object_id, self.subject)

    def __init__(self, user_id=None, subject=None, comment=None, object_id=None, type=None):
        self.user_id    = user_id
        self.subject    = subject
        self.comment    = comment
        self.object_id  = object_id
        self.type       = type
        self.time       = now()

class helper(object):
    @transaction(ctx)
    def set(self, **kwargs):
        for k,v in kwargs.items():
            if getattr(self,k) != v:
                setattr(self, k,v)

class Noteable(helper):
    def _get_notes(self):
        return Note.select(and_(note.c.object_id==self.id, note.c.type==self.mapper.tables[0].name), order_by=[note.c.time])
    notes = property(_get_notes)

    def add_note(self, user, subject, comment):
        n = Note(user_id=user.id, subject=subject, comment=comment, object_id=self.id, type=self.mapper.tables[0].name)
        ctx.current.flush()
        return n

class User(object):
    def __repr__(self):
        return "{User %s %s}" % (self.fname, self.lname)

    def __init__(self, userid=None, fname=None, lname=None, email=None, active=True, roles=None, password=None):
        self.userid = userid
        self.fname = fname
        self.lname = lname
        self.email = email
        self.active = active
        self.password = None
        if roles:
            for role in roles:
                print 'add', role

    @transaction(ctx)
    def set(self, **kwargs):
        for k,v in kwargs.items():
            if k == 'roles':
                self.set_newroles(v)
            elif k == 'password':
                self.set_password(v)
            else :
                if getattr(self,k) != v:
                    setattr(self, k,v)

    @transaction(ctx)
    def create(self, userid, fname, lname, email, active=True, roles=None, password=None):
        """Create a new user, roles or newroles should be a list of strings"""
        u = User(userid=userid, fname=fname, lname=lname, email=email, active=active)
        if roles:
            for role in roles:
                u.add_role_by_name(role)

        if password:
            u.set_password(password)

        ctx.current.flush()
        return u
    create = classmethod(create)

    def set_newroles(self, roles):
        all = [r.name for r in Role.select()]
        current = self.rolenames
        for r in all:
            if r not in roles:
                self.remove_role_by_name(r)
        for r in roles:
            self.add_role_by_name(r)
        ctx.current.flush()


    def _get_rolenames(self):
        return [x.name for x in self.roles]
    rolenames = property(_get_rolenames)

    def has_rolename(self, role):
        return role in self.rolenames

    def remove_role_by_name(self, role):
        if self.has_rolename(role):
            self.roles.remove(Role.get_by(name=role))

    def add_role_by_name(self, role):
        if not self.has_rolename(role):
            self.roles.append(Role.get_by(name=role))

class Role(object):
    def __repr__(self):
        return "{Role %s - %s}" % (self.name, self.description)

    def __init__(self, name=None, description=None):
        self.name = name
        self.description = description
    
class Campus(Noteable):
    def __repr__(self):
        return "{Campus %s - %s}" % (self.id, self.name)

    def __init__(self, name=None, address=None, lat=None, lng=None):
        self.name = name
        self.address = address
        self.lat = lat
        self.lng = lng

    @classmethod
    def add(self, name, address=None, lat=None, lng=None):
        c = Campus(name, address, lat, lng)
        ctx.current.flush()
        return c

    @transaction(ctx)
    def add_building(self, name, shortname, dorm=False):
        b = Building(name=name, shortname=shortname, dorm=dorm)
        b.campus = self
        return b


class Building(Noteable):

    def __init__(self, name=None, shortname=None, dorm=False, lat=None, lng=None):
        self.name = name
        self.shortname = shortname
        self.dorm = dorm
        self.lat = lat
        self.lng = lng

    def __repr__(self):
        return "{Building %s - %s}" % (self.id, self.name)

    def get_room_by_number(self, number):
        """Find the room with number "number" that is in this building"""
        try :
            return Room.selectone(and_(Room.c.building_id==self.id, Room.c.number==number))
        except InvalidRequestError:
            return None

    def find(self, campus=None, shortname=None):
        #if id:
        #    return self.mapper.get(id)
        
        if campus and shortname:
            crit = []
            crit.append(Campus.c.name==campus)
            crit.append(Campus.c.id==Building.c.campus_id)
            crit.append(Building.c.shortname==shortname)
            return Building.selectone(and_(*crit))

        return self.select()
    find = classmethod(find)

    @transaction(ctx)
    def add_room(self, number, name=None, parent_room=None):
        number = number.strip()

        num, sub = misc.split_subroom(number)
        if sub:
            number = num+sub.lower()
            if not parent_room:
                nr = self.add_room(num, parent_room=parent_room)
                parent_room = nr
        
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

class Room(Noteable):
    def __repr__(self):
        return "{Room %s - %s}" % (self.id, self.number)

    def __init__(self, number=None, parent_room=None, name=None):
        self.number = number
        self.name = name
        self.parent_room = parent_room

    @transaction(ctx)
    def add_closet(self, name, howto_find):
        name = name.strip()
        c = Closet(name=name, howto_find=howto_find)
        self.closet = c
        return c

    @transaction(ctx)
    def add_jack(self, user, number, closet):
        j = Jack.add(user, number, room=self, closet=closet)
        return j

class Jack(Noteable):
    def __repr__(self):
        return "{Jack %s - %s}" % (self.id, self.number)

    def __init__(self, subroom=None, number=None, status=None):
        self.subroom = subroom
        self.number = number
        self.status = status

    @transaction(ctx)
    def add(self, user, number, room=None, closet=None):
        number = number.strip()
    
        if room is None and closet is None:
            raise RuntimeError("Both room and closet can not be None")
        r = room or closet.room

        number = number.upper()

        j = r.building.find_jack(number)
        if j:
            raise IntegrityError("Jack %s already exists in %s" % (number, r.building.name))
        j = Jack(number=number)
        j.status = 'disconnected'

        j.room = room
        j.closet = closet
        j.add_history(user, 'added', completed=True)

        #this will raise an assertion if 2 are found, and roll back the transaction
        j = r.building.find_jack(number)
        return j
    add = classmethod(add)


    @transaction(ctx)
    def add_history(self, user, type, port=None, completed=False,note=None):
        if completed:
            completed = now()
        else :
            completed = None
        history = JackHistory(user=user, type=type, completed=completed, note=note)
        history.port = port
        history.jack = self
        #self.history.append(history)
        return history


    @transaction(ctx)
    def change_room(self, user, room):
        if self.room.building != room.building:
            return
        if not room:
            return
        if self.room is room:
            return

        note = "Jack %s moved from room %s to room %s" % (self.number, self.room.number, room.number)

        self.room = room
        ctx.current.flush()
        
        h = self.add_history(user=user, type='change_room', completed=True,note=note)
        return h

    @transaction(ctx)
    def change_closet(self, user, newcloset):
        if self.room.building != newcloset.room.building:
            return
        if not newcloset:
            return
        if newcloset is self.closet:
            return
        
        if self.closet:
            old_name = self.closet.name
        else:
            old_name = 'Unknown'

        note = "Jack moved from closet %s to closet %s" % (old_name, newcloset.name)
        self.closet = newcloset
        h = self.add_history(user=user, type='change_closet', completed=True, note=note)
        return h

class Closet(Noteable):
    def __repr__(self):
        return "{Closet %s - %s}" % (self.id, self.name)

    def display_name(self):
        return self.name
    display_name = property(display_name)
    
    def __init__(self, name=None, howto_find=None):
        self.name= name
        self.howto_find=howto_find


    @transaction(ctx)
    def add_jack(self, user, number, room):
        j = Jack.add(user, number, room, closet=self)
        return j

    def find(self, campus, shortname, number):
        return Room.select(and_(Campus.c.name==campus,Building.c.shortname==shortname, Room.c.number==number, Campus.c.id == Building.c.campusID))[0].closet
    find = classmethod(find)



class JackHistory(object):

    def __init__(self, user=None, type=None, added=None, completed=None,note=None, approved=False):
        if completed:
            completed = now()
        else :
            completed = None

        self.user = user
        self.type = type
        self.added= now()
        self.completed = completed
        self.note = note
        self.approved = False


    def incomplete(self):
        return self.select(self.c.completed == None)
    incomplete = classmethod(incomplete)

    def complete(self, offset=0, limit=20):
        return self.select(not_(self.c.completed == None), limit=limit, offset=offset, order_by=[desc(self.c.added)])
    complete = classmethod(complete)

assign_mapper(ctx, Role, role)

assign_mapper(ctx, User, user, properties = {
    'roles': relation(Role.mapper, role_users, backref='users', lazy=False)
})

assign_mapper(ctx, Note, note, properties = {
    'user': relation(User.mapper)
})

assign_mapper(ctx, JackHistory, jackhistory, order_by=[jackhistory.c.added], properties = {
    'user': relation(User.mapper)
})


assign_mapper(ctx, Jack, jack, order_by=[jack.c.number],properties = {
    'history': relation(JackHistory, backref='jack', order_by=[jackhistory.c.added]),
}) 


assign_mapper(ctx, Closet, closet, order_by=[closet.c.name], properties = {
    'jacks':   relation(Jack, backref='closet'),
})

assign_mapper(ctx, Room, room, order_by=[room.c.number], properties = {
    'subrooms': relation(Room, backref=backref("parent_room", remote_side=[room.c.id])),
    'closet': relation(Closet, backref='room', uselist=False),
    'jacks':  relation(Jack, backref='room'),
})

assign_mapper(ctx, Building, building, properties = {
    'rooms':relation(Room, lazy=True, primaryjoin=and_(building.c.id==room.c.building_id, room.c.parent_room_id==None)),
    'all_rooms': relation(Room, backref='building', lazy=True),
})

assign_mapper(ctx, Campus, campus, order_by=[campus.c.name], properties = {
    'buildings': relation(Building, backref='campus', order_by=[building.c.name]),
})

class misc:
    @classmethod
    def split_subroom(self, room_number):
        """Splits a room number into a number and a subroom"""
        parts =  re.split('(\D*\d+)', room_number, 1)
        if len(parts)==1:
            return parts[0], None
        blank, r, sr = parts
        if sr == '':
            sr = None
        return r, sr

objects = dict(campus = Campus, building=Building, room=Room, jack=Jack, closet=Closet)

metadata.create_all()
def initial_setup():
    roles = Role.select()
    if not roles:
        role.insert().execute(
            {'name': 'telecomm', 'description': 'Telecommunications Staff'},
            {'name': 'tc',       'description': 'Technical Coordinator'},
            {'name': 'view',     'description': 'view stuff'},
            {'name': 'admin',    'description': 'site administrator'},
        )
    u = User.get_by(userid='default')
    if not u:
        User.create('default','default',None,None, True, ['view'])


initial_setup()

__all__ = ['Campus','Building','Room','Closet','Jack','User','Role','JackHistory','Note','misc', 'IntegrityError','SQLError', 'ctx']
