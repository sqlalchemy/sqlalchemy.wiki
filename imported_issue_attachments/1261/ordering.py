import datetime
from sqlalchemy.orm import sessionmaker
from sqlalchemy import Column, ForeignKey
from sqlalchemy.types import Integer, Unicode, DateTime
from sqlalchemy.sql import functions
from sqlalchemy import create_engine
from sqlalchemy.orm import relation, backref
from sqlalchemy.orm.collections import attribute_mapped_collection
from sqlalchemy.ext.declarative import declarative_base

engine = create_engine('sqlite:///:memory:', echo=False)
BaseObject = declarative_base()

class Page(BaseObject):
    __tablename__ = "page"

    id = Column(Integer(), primary_key=True, autoincrement=True)


class Comment(BaseObject):
    __tablename__ = "comment"

    id = Column(Integer(), primary_key=True, autoincrement=True)
    when = Column(DateTime(), nullable=False, index=True, default=functions.now())
    title = Column(Unicode(128), nullable=False)
    page_view_id = Column(Integer(),
            ForeignKey(Page.id,  onupdate="CASCADE", ondelete="CASCADE"),
            nullable=False, index=True)
    page_view = relation(Page, 
        backref=backref("comments", order_by=when,
                            cascade="all, delete, delete-orphan"))


Session = sessionmaker()
Session.configure(bind=engine)
Page.metadata.create_all(engine)

session=Session()
yesterday=datetime.date.today()-datetime.timedelta(1)
tomorrow=datetime.date.today()+datetime.timedelta(1)

page=Page()
session.add(page)
page.comments.append(Comment(title=u"Tomorrow", when=tomorrow))
page.comments.append(Comment(title=u"Yesterday", when=yesterday))
session.flush()

print "Comment ordering: " + " ".join([c.title for c in page.comments])
print "Expiring"
session.expire(page)
print "Comment ordering: " + " ".join([c.title for c in page.comments])

