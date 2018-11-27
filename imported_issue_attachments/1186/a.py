#PropLoader compares
#"A0".db_id = ?
#? = "A1".db_id
#which ought to be equivalent - but are deemed different hence SQL fires.

from sqlalchemy import *
from sqlalchemy.orm import *
meta = MetaData( 'sqlite:///')
meta.bind.echo=True

#import logging
#logging.getLogger( 'sqlalchemy.orm').setLevel( logging.DEBUG)

class Base( object):
    idname = 'db_id'
    def __init__( me, **kargs):
        for k,v in kargs.iteritems(): setattr( me, k, v)
    def __str__( me):
        r = me.__class__.__name__ +'/id='+ str( getattr( me, me.__class__.idname))
        try: r += '/'+ str( me.name)
        except AttributeError: pass
        return r

table_A0 = Table( 'A0', meta,
    Column( 'pp', String(length=100, ),   ),
    Column( 'atype',   type_= String(length=100, ), ),
    Column( 'db_id',   primary_key= True,   type_= Integer, ),
)
table_A1 = Table( 'A1', meta,
    Column( 'name', String(length=100, ),   ),
    Column( 'db_id', Integer, ForeignKey( 'A0.db_id', ),   autoincrement= False,   primary_key= True, ),
)
table_B = Table( 'B', meta,
    Column( 'name', String(length=100, ),   ),
    Column( 'db_id',   primary_key= True,   type_= Integer, ),
    Column( 'ax_id', Integer, ForeignKey( 'A1.db_id', ),   autoincrement= False, ),
)

meta.create_all()

class A0( Base):
    props = ['db_id', 'pp']
class A1( A0):
    props = ['db_id', 'pp', 'name']
class B( Base):
    props = ['db_id', 'name']

mapper_A0 = mapper( A0, table_A0,
            polymorphic_identity= 'A0',
            polymorphic_on= table_A0.c.atype,
            with_polymorphic= ('*', outerjoin( table_A0, table_A1, table_A1.c.db_id == table_A0.c.db_id, ) ),
            )

mapper_A1 = mapper( A1, table_A1,
            inherits= mapper_A0,
            polymorphic_identity= 'A1',
            )
mapper_A1.add_property( 'bs', relation( B,
            backref= 'ax',
            lazy= True,
            uselist= True,
            ) )

mapper_B = mapper( B, table_B,)

if 'test':
    b1 = B()
    a = A1()
    a.name = 'anna'
    a.bs.append( b1)
    session = create_session()
    session.save(a)
    session.flush()
    session.clear()

    a = session.query( A1).first()

    print '-----------'
    print
    for b in session.query( B).filter( B.ax == a):
        print 'BBB:', b.db_id
        print 'AAA:', b.ax


