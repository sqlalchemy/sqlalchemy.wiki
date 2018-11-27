import unittest
from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.ext.orderinglist import ordering_list

Base = declarative_base()


class Link(Base):
    __tablename__ = 'Link'
    id = Column(Integer, primary_key=True)
    doc_id = Column(Integer, ForeignKey('Doc.id'), nullable=False)
    order = Column(Integer, nullable=False, default=0)


class Doc(Base):
    __tablename__ = 'Doc'
    id = Column(Integer, primary_key=True, autoincrement=True)
    links = relationship(
        Link,
        collection_class=ordering_list('order', reorder_on_append=True),
        order_by=[Link.order]
    )

doc = Doc()
doc.links = [Link(id=1), Link(id=2), Link(id=3)]

assert [0, 1, 2] == [link.order for link in doc.links]

doc.links = [Link(id=4), doc.links[1], doc.links[2]]

assert [0, 1, 2] == [link.order for link in doc.links]
