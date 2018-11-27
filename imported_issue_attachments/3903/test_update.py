#!/usr/bin/env python
from __future__ import print_function

from sqlalchemy import (
    Boolean,
    Column,
    create_engine,
    ForeignKey,
    Integer,
    Sequence,
    String,
    union,
)
from sqlalchemy.orm import(
    backref,
    relationship,
    sessionmaker,
)
from sqlalchemy.ext.declarative import declarative_base

engine = create_engine('sqlite:///:memory:')
Session = sessionmaker(engine)

Base = declarative_base()


class AbstractFile(Base):
    __tablename__ = 'files'
    id = Column('file_id', Integer, Sequence('file_seq'), primary_key=True)
    template_id = Column(Integer, ForeignKey('files.file_id'))
    path = Column(String(250))
    is_template = Column(Boolean, nullable=False, default=False)
    is_deleted = Column(Boolean, nullable=False, default=False)

    __mapper_args__ = {
        'polymorphic_on': is_template,
    }


class File(AbstractFile):

    __mapper_args__ = {
        'polymorphic_identity': False,
    }

    template = relationship('FileTemplate',
                            backref=backref('files'),
                            remote_side=[AbstractFile.id])


class FileTemplate(AbstractFile):

    __mapper_args__ = {
        'polymorphic_identity': True,
    }


Base.metadata.create_all(engine)

session = Session()

session.add_all([
    FileTemplate(path='template', files=[
        File(path='template/file'),
    ])
])
session.flush()

files = session.query(File).count()
assert files == 1, files
count = session.query(File).update({'is_deleted':True})
assert count == files, count

