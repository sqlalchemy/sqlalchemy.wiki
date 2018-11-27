#! /usr/bin/python3
# -*- coding: utf-8 -*-


"""Database management with SQLAlchemy and SQLite"""
from sqlalchemy                 import (Column, Integer, Unicode, MetaData,
                    ForeignKey, create_engine, UniqueConstraint)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# define the tables
Base = declarative_base()

class Md1(Base):
    __tablename__   = 'md1'
    id              = Column(Integer, primary_key=True)
    sha156          = Column(Unicode(64), nullable=False, unique=True,
                      index=True)

class Md2(Base):
    __tablename__   = 'md2'
    id              = Column(Integer, primary_key=True)
    sha256          = Column(Unicode(64), nullable=False, unique=True,
                      index=True)

class Fileinfo(Base):
    __tablename__   = 'fileinfo'
    file            =  Column(Unicode(100), primary_key=True)
    md256_id        =  Column(Integer, ForeignKey("md1.id"), index=True)

def main():
    engine    = create_engine('sqlite:///test3.db', echo=True) #False) #True)
    metadata  = MetaData(bind=engine)
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()

    """
    SELECT fileinfo.file, md2.id, md1.sha156
    FROM fileinfo
    JOIN md1 ON md1.id = fileinfo.md256_id
    JOIN md2 ON md2.sha256 = md1.sha156
    """

    for row in (session.query(Fileinfo.file, Md2.id, Md1.sha156).
                join(Md1).join(Md2, Md2.sha256 == Md1.sha156)):
        print(row.id, row.file)

if __name__ == '__main__':
    main()


