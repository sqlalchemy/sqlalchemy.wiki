#$Id: bidir-proba.py 911 2007-02-08 08:47:59Z sdobrev $

from sqlalchemy import *
meta = BoundMetaData( 'sqlite:///:memory:')
import sys
meta.engine.echo = 'echo' in sys.argv

table = Table('table1', meta,
        Column('name', String, ),
        Column('alias', String, ),
        Column('age', Integer, ),
        Column('id', Integer, primary_key=True),
#        Column('t2_id', Integer, ForeignKey('table2.id', use_alter=True, name='ztableid_fk'))
    )

meta.create_all()

class A( object):
    def __init__( me, **kargs):
        for k,v in kargs.iteritems():
            setattr( me,k,v)
    def __str__( me):
        return 'A/'+ ','.join( str(v) for k,v in me.__dict__.iteritems() if not k.startswith('_') )

m = mapper( A, table)

session = create_session()
a = A( name='aaa', age=22, alias='oy')
b = A( name='baa', age=23, alias='ba')
c = A( name='aac', age=24, )
d = A( name='aac22', age=25, alias='22')
for x in a,b,c,d: session.save( x)
session.flush()

def test( title, clause, expect):
    print '--------', title, ':', clause
    q = session.query( A).select( clause)
    r = [str(x) for x in q]
    r.sort()
    print ' ', r
    expect = [str(x) for x in expect]
    expect.sort()
    print expect != r and ' FAIL' or ' ok'
    #assert expect == r

test( 'endswith str/aa',        table.c.name.endswith( 'aa'),       [a,b] )
test( 'startswith str/aa',      table.c.name.startswith( 'aa'),     [a,c,d] )
test( 'like column',            table.c.name.like( table.c.alias +'%' ), [b] )
test( 'startswith column',      table.c.name.startswith( table.c.alias), [b] )
test( 'endswith column',        table.c.name.endswith( table.c.alias),  [d])
test( 'endswith column+str/a',  table.c.name.endswith( table.c.alias+'a'), [b] )
test( 'endswith column+str/a',  table.c.name.endswith( 'c'+table.c.alias), [d] )
test( 'endswith literal str/aa',table.c.name.endswith( literal('aa') ),    [a,b] )
test( 'in list-of-str',         table.c.name.in_( 'aaa', 'aac' ),  [a,c] )
test( 'in list-of-str/literal', table.c.name.in_( literal('aaa'), 'aac' ),  [a,c] )

# vim:ts=4:sw=4:expandtab
