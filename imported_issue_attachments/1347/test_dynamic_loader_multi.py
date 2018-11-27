from sqlalchemy import (Column,
                        Table,
                        String,
                        Integer,
                        ForeignKey,
                        MetaData,
                        create_engine)
from sqlalchemy.orm import dynamic_loader
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

engine = create_engine('sqlite://')
Base = declarative_base(metadata=MetaData())
Session = sessionmaker(bind=engine)
UserPost = Table('userpost', Base.metadata,
    Column('linkuserid', Integer, ForeignKey('tblUser.userID')),
    Column('linkpostid', Integer, ForeignKey('tblPost.postID')),
)

class User(Base):

    __tablename__ = 'tblUser'

    userID = Column(Integer, primary_key=True)
    userUsername = Column(String)

    relPosts = dynamic_loader('Post', cascade='all', secondary=UserPost)


class Post(Base):

    __tablename__ = 'tblPost'

    postID = Column(Integer, primary_key=True)
    postName = Column(String)

Base.metadata.create_all(bind=engine)

s = Session()
user = User(userUsername='foo')
post = Post(postName='boo')
s.add_all([user, post])
s.commit()

s = Session()
user = s.query(User).first()
post = s.query(Post).first()
user.relPosts.append(post)
s.add(user)
s.commit()

s = Session()
user = s.query(User).first()
assert user.relPosts.all() != [], "user.relPosts is empty: %r" % user.relPosts.all()
