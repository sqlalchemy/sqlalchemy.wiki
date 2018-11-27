from sqlalchemy import (
    create_engine,
    Column,
    Text,
    Integer,
)
from sqlalchemy.orm import (
    scoped_session,
    sessionmaker,
    column_property,
)
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class NameMissing(Base):
    __tablename__ = 'name_missing'
    id = Column(Integer, primary_key=True)
    name = Column(Text)
    name_alias = column_property(name)

    def __init__(self, id, name):
        self.id = id
        self.name = name

class NameOK(Base):
    __tablename__ = 'name_ok'
    id = Column(Integer, primary_key=True)
    name = Column(Text)
    name_alias = column_property(name+'')

    def __init__(self, id, name):
        self.id = id
        self.name = name

engine = create_engine('sqlite://')
Base.metadata.create_all(engine)
dbsession = scoped_session(sessionmaker(bind=engine))
new_name_missing = NameMissing(1, 'foobar')
dbsession.add(new_name_missing)
new_name_ok = NameOK(1, 'foobar')
dbsession.add(new_name_ok)
dbsession.commit()

name_missing = dbsession.query(NameMissing).first()
print name_missing.__mapper__.columns.keys()

name_ok = dbsession.query(NameOK).first()
print name_ok.__mapper__.columns.keys()
