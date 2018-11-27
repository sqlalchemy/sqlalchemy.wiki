import sqlalchemy, sqlalchemy.orm
from sqlalchemy import Column, Integer
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()
class Foo(Base):
    __tablename__ = 'foo'
    id = Column(Integer, autoincrement=True, primary_key=True)

engine = sqlalchemy.create_engine('sqlite:///:memory:')
Base.metadata.create_all(engine)
session = sqlalchemy.orm.sessionmaker(bind=engine)()

for n in range(0, 1000):
    session.add(Foo())
session.commit()

# This prints 0
print 'delete[string]:', session.query(Foo).filter('id < :x').params(x=100).delete()

# This prints 99
print 'delete[bind]:', session.query(Foo).filter(Foo.id < 100).delete()

session.commit()
