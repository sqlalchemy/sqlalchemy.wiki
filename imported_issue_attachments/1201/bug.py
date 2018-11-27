from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine, MetaData, Column, Unicode, Integer, ForeignKey, Sequence
from sqlalchemy.orm import relation, backref, synonym
from sqlalchemy.ext.declarative import declarative_base

DeclarativeBase = declarative_base()

engine = create_engine('sqlite:///:memory:')
md = DeclarativeBase.metadata
md.bind = engine

Session = sessionmaker(engine)
DBSession = Session()


class Parent(DeclarativeBase):

     __tablename__ = 'parent'
    
     id = Column(Integer, Sequence('S_PARENT', optional=True), autoincrement=True, primary_key=True)

     name = Column(Unicode(100), unique=True)

     def __init__(self, **kw):
         for key, value in kw.iteritems():
             setattr(self, key, value)

     def __repr__(self):
         return '<Parent: %s>' % self.name

class Parent2(DeclarativeBase):

     __tablename__ = 'parent2'
    
     id = Column(Integer, Sequence('S_PARENT2', optional=True), autoincrement=True, primary_key=True)

     name = Column(Unicode(100), unique=True)

     def __init__(self, **kw):
         for key, value in kw.iteritems():
             setattr(self, key, value)

     def __repr__(self):
         return '<Parent2: %s>' % self.name


class Child(DeclarativeBase):

     __tablename__ = 'child'
    
     id = Column(Integer, Sequence('S_CHILD', optional=True), autoincrement=True, primary_key=True)
         
     name = Column(Unicode(100), nullable=False)

     parent_id = Column(Integer, ForeignKey("parent.id", ondelete="CASCADE"), nullable=False)
     parent = relation(Parent, backref=backref('children', order_by=id))

     parent2_id = Column(Integer, ForeignKey("parent2.id", ondelete="CASCADE"), nullable=False)
     parent2 = relation(Parent2, backref=backref('children', order_by=id))

#     UniqueConstraint('bogus', 'name') # TODO: report bug, having nonexistent column name did not raise an error here

     def __init__(self, **kw):
         for key, value in kw.iteritems():
             setattr(self, key, value)

     def __repr__(self):
         return '<Child: %s>' % self.name

md.create_all()

def create_parent():
    p = Parent(name = u'tmp')
    DBSession.save(p)

def create_parent2():
    p2 = Parent2(name = u'tmp')
    DBSession.save(p2)

def add_child():
    p = DBSession.query(Parent).filter(Parent.name == u'tmp').one()
    p2 = DBSession.query(Parent2).filter(Parent2.name == u'tmp').one()
    # print p.children # uncommenting this prevents the error
    c = Child(name=u'the child', parent2=p2)
    p.children.append(c)
    DBSession.flush()

def do_it():
    create_parent()
    create_parent2()
    add_child()
