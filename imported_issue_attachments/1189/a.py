from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base( engine= create_engine( 'sqlite://', echo=True))
Base.__repr__ = lambda me: '/'.join( [me.__class__.__name__, me.name] + [ b+'='+str(getattr(me,b)) for b in getattr(me,'_attrs',[]) ] )
Base._attrs = []
class B(Base):
    __tablename__ = 'b'
    id = Column(Integer, primary_key=True)
    name = Column(Text())
    type = Column( String(20))
    __mapper_args__ = dict( polymorphic_on= type,
                with_polymorphic= ('*', None),  #trigger, no idea how to write proper one
                polymorphic_identity= 'b' )

class A(Base):
    __tablename__ = 'a'
    id = Column(Integer, primary_key=True)
    name = Column(Text())
    link = relation( B, uselist=False, backref='back')   #relation * to 1
    link_id = Column(Integer, ForeignKey('b.id'))
    type = Column( String(20))
    __mapper_args__ = dict( polymorphic_on= type,
                with_polymorphic= ('*', None),  #trigger
                polymorphic_identity= 'a' )
    _attrs = 'link'.split()

if 0:
    class C( B): #via joined inh
        __tablename__ = 'c'
        id = Column(Integer, ForeignKey('b.id'), primary_key=True)
        age = Column(Integer())
        __mapper_args__ = dict( polymorphic_identity= 'c' )
        _attrs = 'age'.split()

    class D(A):
        __tablename__ = 'd'
        id = Column(Integer, ForeignKey('a.id'), primary_key=True)
        dede = Column(Text())
        __mapper_args__ = dict( polymorphic_identity= 'd' )
        _attrs = 'dede'.split()
else:
    def C(age=None,**kargs): return B(**kargs)

#B.__mapper_args__['with_polymorphic'] = ('*', B.__table__.outerjoin( C.__table__) )
#compile_mappers()
Base.metadata.create_all()

sess = create_session()
for b in B(name='b1'), A(name='a1', link= C(name='c1',age=3) ), C(name='c2',age=6), A(name='a2'):
    sess.add( b)
sess.flush()
sess.clear()
#print '\n',11111, sess.query( B).all()
#print '\n',22222, sess.query( A).all()
#print '\n',33333, sess.query( C).all()

#print '=============== these has to give same result - A1 and C1'
#print '\n (a,b).join.link\n',    sess.query( A,B).join( A.link).all()   #
#print '\n (b.a).join.back\n',    sess.query( B,A).join( B.back).all()
#print '\n a.join.link.add(b)\n', sess.query( A).join( A.link).add_entity(B).all()
#print '\n a.add(b).join.link\n', sess.query( A).add_entity(B).join( A.link).all()
#print '\n b.join.back.add(a)\n', sess.query( B).join( B.back).add_entity(A).all()
#print '\n b.add(a).join.back\n', sess.query( B).add_entity(A).join( B.back).all()

print '=============== these has to give same result?'
print '\n (a,b.name)...\n',   sess.query( A,B.name).all()
print '\n a...add(b.name)\n', sess.query( A).add_entity( B.name).all()   #does not work, treats B.name as klas/mapper

#sess.query( B).join(C).filter( C.age > 20).all()

