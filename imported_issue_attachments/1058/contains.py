from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.ext.declarative import *
    
engine = create_engine('sqlite://', echo = True)
Base = declarative_base(engine=engine)
Session = sessionmaker(bind=engine)
session = Session()
    
secondary = Table('secondary', Base.metadata,
    Column('foo_id', Integer, ForeignKey('foo.id'), nullable=False),
    Column('bar_id', Integer, ForeignKey('bar.id'), nullable=False)) 
    
class Foo(Base):
    __tablename__ = 'foo'
    id = Column(Integer, primary_key=True)
    
class Bar(Base):
    __tablename__ = 'bar'
    id = Column(Integer, primary_key=True)
    foos=relation('Foo', secondary=secondary)
          
Base.metadata.create_all()

bar, foo1, foo2 = Bar(), Foo(), Foo()
for obj in bar, foo1, foo2: session.save(obj)
    
bar.foos.append(foo1)
bar.foos.append(foo2)
session.flush()

# bar.foos contains both foo1 and foo2, so it should be found here
assert session.query(Bar).filter(Bar.foos.contains(foo1))\
                         .filter(Bar.foos.contains(foo2)).count()
