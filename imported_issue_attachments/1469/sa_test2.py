from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.ext.declarative import declarative_base

metadata = MetaData()
metadata.bind = 'sqlite:///'
sm = sessionmaker()
session = scoped_session(sm)

class DeclarativeBase(object):
    @classmethod
    def add_session(cls, session):
        cls.query = session.query_property()

Declarative = declarative_base(metadata=metadata, cls=DeclarativeBase)

class Post(Declarative):
    __tablename__ = "posts"
    post_id       = Column(Integer, primary_key=True)
    message       = Column(UnicodeText, nullable=True)

    def __repr__(self):
        return "<%s('%s', '%s')>" % (self.__class__.__name__, self.post_id, self.message)

class DeletedPost(Post):
    __tablename__ = "deleted_posts"
    __mapper_args__ = {'concrete':True}
    post_id       = Column(Integer, primary_key=True)
    message       = Column(UnicodeText, nullable=True)
    
    def __init__(self, post):
        for key in post.__class__.__mapper__.c._data:
            self.__setattr__(key, post.__getattribute__(key))

metadata.create_all()
Post.add_session(session)
session.add(Post(message=u'1'))
session.add(Post(message=u'2'))
session.add(Post(message=u'3'))
session.commit()
posts = Post.query.all()
print posts

deleted_post = DeletedPost(posts[-1])
session.delete(posts[-1])
session.add(deleted_post)
session.commit()
print Post.query.all()
print DeletedPost.query.all()
