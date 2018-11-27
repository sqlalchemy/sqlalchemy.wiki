from sqlalchemy import *
import logging
logging.basicConfig()

log= logging.getLogger("bug")
log.setLevel( logging.DEBUG )

engine= create_engine( 'sqlite:///./bug.db' )
connection= engine.connect()
metadata= BoundMetaData( engine )

stuff = Table('twoKinds', metadata, 
    Column('key', Integer, primary_key=True),
    Column('subtype', String(10), nullable=True),
    Column('status', String(10), nullable=True),
    Column('groupName', String(10), nullable=True),
    Column('amount', Numeric(10,2), nullable=True),
)
stuff.create(checkfirst=True)

qrySingle= select(
    [stuff.c.groupName,stuff.c.amount,literal(1)],
    and_(stuff.c.status=='unmatched',
         stuff.c.subtype=='single'))
log.info( "Single: %s", qrySingle )
qryMulti= select(
    [stuff.c.groupName,func.sum(stuff.c.amount),literal(2)],
    and_(stuff.c.status=='unmatched',
         stuff.c.subtype=='multi'),
    group_by=[stuff.c.groupName])
log.info( "Multiple: %s", qryMulti )
invQry= union( qrySingle, qryMulti )
log.info( "Union: %s", invQry )
