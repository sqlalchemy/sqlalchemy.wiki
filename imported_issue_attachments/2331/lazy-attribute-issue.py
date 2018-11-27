#!/usr/bin/python

from sqlalchemy import create_engine
engine = create_engine('sqlite:///:memory:', echo=False)

from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, contains_eager, eagerload, sessionmaker

Base = declarative_base()

from sqlalchemy import Column, Integer, Unicode, ForeignKey

class Project(Base):
    __tablename__ = 'projects'
    id = Column(Integer, primary_key=True)
    configs = relationship("Config", backref="project", lazy="subquery")

# N.B.
# lazy = "subquery"
# - SQLAlchemy 0.6.6 gives a warning for the join-style query
# - SQLAlchemy 0.7.2 gives a warning for the eagerload-style query
# lazy = "joined"
# - SQLAlchemy 0.6.6 runs both styles of query without warnings
# - SQLAlchemy 0.7.2 gives a warning for the eagerload-style query

class Config(Base):
    __tablename__ = 'configs'
    id = Column(Integer, primary_key=True)
    projectId = Column(Integer, ForeignKey("projects.id"), index=True, nullable=False)

Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)
session = Session()

project1 = Project()
session.add(project1)
session.add(Config(project=project1))
session.add(Config(project=project1))

project2 = Project()
session.add(project2)

session.commit()

print "Running eagerload style query"
session.query(Project).options(eagerload(Project.configs)).contains_eager(Project.configs, Config.project)).all()

session.commit()

print "Running join style query"
session.query(Project).outerjoin(Config).options(contains_eager(Project.configs, Config.project)).all()

