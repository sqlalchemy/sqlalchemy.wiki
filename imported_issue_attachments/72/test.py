from sqlalchemy import *

e = create_engine('sqlite://', echo=True)

c = Table('c', e, 
	Column('c1', Integer, primary_key = True),
	Column('c2', String(20)),
).create()

a = Table('a', e, 
	Column('a1', Integer, primary_key=True),
	Column('a2', String(20)),
	Column('c1', Integer, ForeignKey('c.c1'))
	).create()

c2a1 = Table('ctoaone', e, 
	Column('c1', Integer, ForeignKey('c.c1')),
	Column('a1', Integer, ForeignKey('a.c1'))
).create()
c2a2 = Table('ctoatwo', e, 
	Column('c1', Integer, ForeignKey('c.c1')),
	Column('a1', Integer, ForeignKey('a.c1'))
).create()

b = Table('b', e, 
	Column('b1', Integer, primary_key=True),
	Column('a1', Integer, ForeignKey('a.a1')),
	Column('b2', Boolean)
).create()

class C(object):pass
class A(object):pass
class B(object):pass

assign_mapper(B, b)


assign_mapper(A, a, 
	properties = {
		'tbs' : relation(B, primaryjoin=and_(b.c.a1==a.c.a1, b.c.b2 == True), lazy=False),
	}
)

assign_mapper(C, c, 
	properties = {
		'a1s' : relation(A, secondary=c2a1, lazy=False),
		'a2s' : relation(A, secondary=c2a2, lazy=False)
	}
)

o1 = C.get(1)


