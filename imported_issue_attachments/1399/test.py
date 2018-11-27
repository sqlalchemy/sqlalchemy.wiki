from sqlalchemy import *
from sqlalchemy.orm import sessionmaker, clear_mappers
engine = create_engine("sqlite:///:memory:")
Session = sessionmaker(bind=engine)

from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import validates, relation, backref, dynamic_loader
Base = declarative_base()

class Updates(Base):
    __tablename__ = 'updates'
    id = Column(Integer, primary_key=True)
    tick = Column(Integer, unique=True)

class PlanetRef(Base):
    __tablename__ = 'planet_ref'
    id = Column(Integer, primary_key=True)

class Planet(Base):
    __tablename__ = 'planet'
    id = Column(Integer, ForeignKey(PlanetRef.id, deferrable=True, ondelete='cascade'), index=True, unique=True)
    x = Column(Integer, primary_key=True, autoincrement=False)
    y = Column(Integer, primary_key=True, autoincrement=False)
    z = Column(Integer, primary_key=True, autoincrement=False)

class PlanetHistory(Base):
    __tablename__ = 'planet_history'
    tick = Column(Integer, ForeignKey(Updates.id, deferrable=True, ondelete='cascade'), primary_key=True, autoincrement=False)
    id = Column(Integer, ForeignKey(PlanetRef.id, deferrable=True, ondelete='cascade'), primary_key=True, autoincrement=False)
    x = Column(Integer)
    y = Column(Integer)
    z = Column(Integer)

engine.echo = 'debug'
Base.metadata.bind = engine
Base.metadata.create_all()
