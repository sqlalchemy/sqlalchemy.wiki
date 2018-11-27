from sqlalchemy import *

from sikit.utils import genUID

engine = create_engine( 'postgres://database=distinctbug&user=sifu', echo=True )

items = Table(
    'items', engine,
    Column( 'label', String ),
)

try:
    items.create( )
except:
    pass

items.delete( ).execute( )

items.insert( ).execute( label='unique' )
items.insert( ).execute( label='duplicate' )
items.insert( ).execute( label='duplicate' )

print 'right: ', select(
    [ 'COUNT( DISTINCT label )' ],
    from_obj=[ items ] ).execute( ).fetchall( )
# [(2L,)]

print 'wrong: ', select( 
    [ func.count( 'DISTINCT label' ) ],
    from_obj=[ items ] ).execute( ).fetchall( )
# [(3L,)]

print 'sql error: ', select( 
    [ func.count( items.c.label.distinct( ) ) ],
    from_obj=[ items ] ).execute( ).fetchall( )
# sqlalchemy.exceptions.SQLError: (ProgrammingError) syntax error at or near 
# "items" at character 22
#  'SELECT count(DISTNCT items.label) \nFROM items' {}
