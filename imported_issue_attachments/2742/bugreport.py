import traceback

try:
    import sqlalchemy
    from sqlalchemy.ext.declarative import declarative_base
    from sqlalchemy import *

    print sqlalchemy.__version__
    
    Base = declarative_base()

    class Foo(Base):
        __tablename__ = 'foos'
        id = Column('id', Integer, primary_key=True)
        
        a = Column('a', Integer, nullable=False)
        b = Column('b', Integer, nullable=False)
        
    Index('heuristic',
          (1.) / (Foo.a + Foo.b))
          
    engine = create_engine('postgresql://test:test@localhost:5432/test', echo=True)

    Base.metadata.create_all(engine)
except Exception,e:
    traceback.print_exc()

raw_input()