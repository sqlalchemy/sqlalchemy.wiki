from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column
from sqlalchemy import Boolean, Integer
from sqlalchemy.schema import PassiveDefault
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class Foo(Base):
    __tablename__ = 'foo'
    id = Column(Integer , primary_key=True)
    # Both columns should default to False, but they don't
    broken_deleted = Column(Boolean , PassiveDefault('f'), nullable=False)
    working_deleted = Column(Boolean , PassiveDefault('f'), nullable=False, default=False)


metadata = Base.metadata
engine = create_engine('sqlite:///:memory:', echo=False)
metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()

f = Foo()
session.add(f)
session.commit()

print 'broken deleted column is: %s' % f.broken_deleted
print 'working deleted column is: %s' % f.working_deleted