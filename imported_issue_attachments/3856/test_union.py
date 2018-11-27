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

a = session.query(FileTemplate.path).filter(FileTemplate.path.startswith('A'))
b = session.query(FileTemplate.path).filter(FileTemplate.path.startswith('B'))

session.add_all([
    FileTemplate(path='A/one'),
    FileTemplate(path='B/two'),
    FileTemplate(path='C/three'),
])
session.flush()

print('# union(a, b) works as expected:\n')
print(union(a, b))
print('')
print(session.execute(union(a, b)).fetchall())

print('')
print('# a.union(b) includes polymorphic discriminator:\n')
print(a.union(b))
print('')
print(a.union(b).all())


'''
# union(a, b) works as expected:

SELECT files.path AS files_path
FROM files
WHERE (files.path LIKE :path_1 || '%%') AND files.is_template IN (:is_template_1) UNION SELECT files.path AS files_path
FROM files
WHERE (files.path LIKE :path_2 || '%%') AND files.is_template IN (:is_template_1)

[(u'A/one',), (u'B/two',)]

# a.union(b) includes polymorphic discriminator:

SELECT anon_1.files_path AS anon_1_files_path                                                                                                                                                                   FROM (SELECT files.path AS files_path                                                                                                                                                                           FROM files                                                                                                                                                                                                      WHERE (files.path LIKE ? || '%%') AND files.is_template IN (?) UNION SELECT files.path AS files_path
FROM files
WHERE (files.path LIKE ? || '%%') AND files.is_template IN (?)) AS anon_1, files
WHERE files.is_template IN (?)

[(u'A/one',), (u'A/one',), (u'A/one',), (u'B/two',), (u'B/two',), (u'B/two',)]
'''
