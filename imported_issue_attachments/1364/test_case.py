from sqlalchemy import *
from sqlalchemy.orm import *

engine = create_engine("sqlite://")
engine.echo=True
metadata = MetaData(bind=engine)                                                                                                           

Session = scoped_session(sessionmaker(autoflush=True, transactional=False, bind=engine))                                                   
mapper=Session.mapper                                                                                                                      

building = Table('building', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String(100),nullable=False),
)

room = Table('room', metadata,
    Column('id', Integer, primary_key=True),
    Column('building_id', Integer, ForeignKey("building.id"),nullable=False,index=True),
    Column('number', String(20),nullable=False),
    UniqueConstraint('building_id', 'number'),
)

closet = Table('closet', metadata,
    Column('id', Integer, primary_key=True),
    Column('room_id', Integer, nullable=False,index=True),
    Column('building_id', Integer, ForeignKey('building.id'),nullable=False,index=True),
    Column('name', String(100),nullable=False),
    ForeignKeyConstraint(['room_id', 'building_id'], ['room.id', 'room.building_id'])
)

jack = Table('jack', metadata,
    Column('id', Integer, primary_key=True),
    Column('room_id', Integer, ForeignKey("room.id"), nullable=False,index=True),
    Column('closet_id', Integer, ForeignKey("closet.id"),nullable=False,index=True),
    Column('number', String(50),nullable=False),
    Column('room_building_id', Integer, ForeignKey('building.id'),nullable=False,index=True),
    ForeignKeyConstraint(['room_id', 'room_building_id'], ['room.id', 'room.building_id']),
    UniqueConstraint('number','room_building_id'),
)

class Jack(object): pass
class Building(object): pass

if  1:
    #this simplified version doesn't work in 0.4 or 0.5
    cjacks = select([room.c.building_id,jack.c.id.label('jack_id'), jack.c.number], and_(
        jack.c.closet_id == closet.c.id,
        closet.c.room_id == room.c.id
        ))# this doesnt help:,from_obj=[room,jack,closet])
    building_jacks = cjacks.alias("building_jacks")
else :
    #really looks like this, which works in 0.4, but not in 0.5:
    rjacks = select([jack.c.room_building_id.label("building_id"), jack.c.id.label('jack_id'), jack.c.number])
    cjacks = select([room.c.building_id,jack.c.id.label('jack_id'), jack.c.number], and_(
        jack.c.closet_id == closet.c.id,
        closet.c.room_id == room.c.id
        ))
    building_jacks = union(rjacks,cjacks).alias("building_jacks")

mapper(Jack, jack)

mapper(Building, building, order_by=[building.c.name], properties = {
    'all_jacks': relation(Jack, building_jacks,primaryjoin=building.c.id==building_jacks.c.building_id,
                 secondaryjoin=jack.c.id==building_jacks.c.jack_id,
                 foreign_keys=[building_jacks.c.building_id,building_jacks.c.jack_id]),
})


metadata.create_all()

b = Building()
b.name = 'test'
Session.add(b)
#Session.save(b)
Session.flush()

print '=' * 100
print len(building_jacks.execute().fetchall())
print '=' * 100
print len(b.all_jacks)
