from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Table, Column, Integer, String, ForeignKey, create_engine
from sqlalchemy.orm import relation, sessionmaker, eagerload

Base = declarative_base()

class Post(Base):
    __tablename__ = 'post'

    id = Column(Integer, primary_key=True)

class Forum(Base):
    __tablename__ = 'forum'

    id = Column(Integer, primary_key=True)
    name = Column(String)
    last_post_id = Column(Integer, ForeignKey('post.id'))
    last_post = relation(Post)

engine = create_engine('sqlite://')
Base.metadata.create_all(engine)

session = sessionmaker(autocommit=False,
                       autoflush=False,
                       bind=engine)

# Works
session().query(Forum).options(eagerload('last_post')).all()

# Fails
session().query(Forum.id, Forum.last_post).options(eagerload('last_post')).all()
