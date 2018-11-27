from sqlalchemy import create_engine, MetaData, Table, Column, Integer
from sqlalchemy.orm import mapper, create_session

engine = create_engine( 'sqlite://', echo=True )
metadata = MetaData()

t = Table( 'test', metadata,
                 Column( 'first', Integer,  primary_key=True),
                 Column( 'second', Integer) )

metadata.create_all( engine )

class T(object):
    def __init__( self, first, second ):
        self.first = first
        self.second = second

mapper( T, t )

session = create_session( bind=engine, autoflush=True, transactional=True )

# populate the table with some test data
session.save( T(0,5) )
session.save( T(1,6) )
session.save( T(2,4) )
session.save( T(3,7) )
session.save( T(4,3) )
session.save( T(5,8) )
session.save( T(6,2) )
session.save( T(7,9) )
session.save( T(8,1) )
session.save( T(9,0) )

session.commit()

q = session.query(T).order_by( T.first )[:5].order_by( T.second )

# The result should be ordered by t.second:
print [r.second for r in q]
