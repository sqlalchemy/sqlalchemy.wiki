from sqlalchemy import *
from sqlalchemy.orm import *
import os
engine = create_engine('sqlite:///:memory:')

Session = scoped_session(sessionmaker(autoflush=True, transactional=False, bind=engine))
mapper=Session.mapper
metadata = MetaData(bind=engine)


jack = Table('jack', metadata, 
    Column('id', Integer, primary_key=True),
    Column('number', String(50),nullable=False),

)
port = Table('port', metadata, 
    Column('id', Integer, primary_key=True),
    Column('name', String(30), nullable=False),
    Column('jack_id', Integer, ForeignKey("jack.id"), index=True),
)


class Jack(object):
    pass
class Port(object):
    pass

mapper(Port, port)

mapper(Jack, jack, properties={
    'port':    relation(Port, backref='jack', uselist=False, lazy=True),
    }
)

def create_objects():
    metadata.create_all()
    p=Port()
    p.name='test port'
    Session.save(p)

    Session.flush()
    Session.clear()

create_objects()
p = Port.query.filter(Port.c.name=='test port').one()

"""This next line runs
2007-10-02 10:45:16,464 INFO sqlalchemy.engine.base.Engine.0x..54 SELECT jack.id AS jack_id, jack.number AS jack_number 
FROM jack 
WHERE jack.id = ? ORDER BY jack.oid 
 LIMIT 1 OFFSET 0
2007-10-02 10:45:16,469 INFO sqlalchemy.engine.base.Engine.0x..54 [None]

why?  Shouldn't the fact that the foreign key is NULL mean that there is no object?
"""
print "=" * 80
engine.echo=True
j =  p.jack
print "=" * 80
