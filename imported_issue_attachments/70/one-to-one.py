from sqlalchemy import *
engine = create_engine('sqlite', {'filename':':memory:'},echo=1)

room = Table('room', engine,
    Column('id', Integer, primary_key=True),
    Column('number', String(20)),
)

closet = Table('closet', engine,
    Column('id', Integer, primary_key=True),
    Column('room_id', Integer, ForeignKey("room.id")),
    Column('name', String(100)),
)

class Room(object):
    def __repr__(self):
        return "{Room %s - %s}" % (self.id, self.number)

    def __init__(self, number = None):
        self.id = None
        self.number = number

class Closet(object):
    def __repr__(self):
        return "{Closet %s - %s}" % (self.id, self.name)

    def __init__(self, name=None):
        self.id=None
        self.name= name

try :
    room.create()
    closet.create()
except :
    pass


assign_mapper(Closet, closet)
assign_mapper(Room, room, order_by=[room.c.number], properties = {
    'closet':  relation(Closet.mapper, backref='room', uselist=False),
})

r = Room('101')
c=Closet('hello')
#r.closet=c
objectstore.commit()
r.delete()
objectstore.commit()
