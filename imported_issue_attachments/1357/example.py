import sqlalchemy as rdb
from sqlalchemy import orm

metadata = rdb.MetaData()

person = rdb.Table('person',
          metadata,
          rdb.Column( "person_id", rdb.Integer, primary_key=True ),
          rdb.Column( "title", rdb.String(250) )
          )

location = rdb.Table(
   "location",
   metadata,
   rdb.Column( "person_id", rdb.Integer, 
        rdb.ForeignKey('person.person_id', ondelete="CASCADE"), primary_key=True ),
   rdb.Column( "name", rdb.String(156), primary_key=True ),           
   rdb.Column( "rooms", rdb.Integer ),      
   )

class Base( object ):
    def __init__( self, **kw):
        for k,v in kw.items():
            setattr( self, k, v )
            
class Person( Base ): pass
class Location( Base ): pass

orm.mapper( Location, location )

orm.mapper( Person, person,
            properties={
                'home': orm.relation( Location,
                                      uselist=False,
                                      primaryjoin=rdb.and_( 
                                          location.c.person_id == person.c.person_id,
                                          location.c.name  == "home" )
                                       ),

                }
            )

metadata.bind = rdb.create_engine('sqlite://', echo=True)
metadata.create_all()

Session = orm.scoped_session( orm.sessionmaker() )

p =Person(title='johnson')
h = Location( name="home",  rooms=4)
p.home = h

Session().add( p )
Session().commit()

p = Session().query( Person ).get(1)

try:
    print p.home
except:
    import pdb, traceback, sys
    traceback.print_exc()
    pdb.post_mortem(   sys.exc_info()[-1] ) 
   


