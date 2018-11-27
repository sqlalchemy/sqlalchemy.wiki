from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import select

metadata = MetaData()
metadata.bind = 'sqlite:///'
sm = sessionmaker()
session = scoped_session(sm)

class DeclarativeBase(object):
    @classmethod
    def add_session(cls, session):
        cls.query = session.query_property()

Declarative = declarative_base(metadata=metadata, cls=DeclarativeBase)


class File(Declarative):
    __tablename__ = "files"
    file_id       = Column(Integer, primary_key=True)
    name          = Column(String(255))

    def __repr__(self):
        return "<%s('%s', '%s')>" % (self.__class__.__name__, self.file_id, self.name)

post_files_table = Table("post_files", metadata,
                         Column("post_id", Integer, ForeignKey('posts.post_id'), index=True),
                         Column("file_id", Integer, ForeignKey('files.file_id'), index=True),
                         )


class Post(Declarative):
    __tablename__ = "posts"
    post_id       = Column(Integer, primary_key=True)
    message       = Column(UnicodeText, nullable=True)

    files         = relation(File, secondary=post_files_table, backref='posts', lazy=False)
    
    def __repr__(self):
        return "<%s('%s', '%s')>" % (self.__class__.__name__, self.post_id, self.message)

deleted_post_files_table = Table("deleted_post_files", metadata,
                                 Column("post_id", Integer, ForeignKey('deleted_posts.post_id'), index=True),
                                 Column("file_id", Integer, ForeignKey('files.file_id'), index=True),
                                 )

class DeletedPost(Post):
    __tablename__ = "deleted_posts"
    __mapper_args__ = {'concrete':True}
    post_id       = Column(Integer, primary_key=True)
    message       = Column(UnicodeText, nullable=True)
    
    files         = relation(File, secondary=deleted_post_files_table, lazy=False)
    
metadata.create_all()
File.add_session(session)
Post.add_session(session)

f = File(name=u"file1")
session.add(f)
session.commit()

p = DeletedPost(message=u"post1")
p.files.append(f)
session.add(p)
session.commit()
print File.query.all()
print DeletedPost.query.all()
print session.execute(select([post_files_table])).fetchall()
print session.execute(select([deleted_post_files_table])).fetchall()
