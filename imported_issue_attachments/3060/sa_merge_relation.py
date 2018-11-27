from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.orm import sessionmaker
 
 
engine = create_engine('sqlite:///')
Base = declarative_base()
 
 
from sqlalchemy import Column, Integer, String
 
class Doc(Base):
    __tablename__ = 'docs'
    id = Column(Integer, primary_key=True, autoincrement=True)
    doc_links = relationship("DocLink", cascade='all, delete-orphan')
    def __repr__(self):
        return '<Doc id={}, doc_links={}'.format(self.id, self.doc_links)
 
 
class Link(Base):
    __tablename__ = 'links'
    id = Column(Integer, primary_key=True, autoincrement=True)
    def __repr__(self):
        return '<Link id={}>'.format(self.id)
 
 
class DocLink(Base):
    __tablename__ = 'doc_link'
    id = Column(Integer, primary_key=True, autoincrement=True)
    doc_id = Column(Integer, ForeignKey(Doc.id), nullable=False)
    doc = relationship(Doc)
    link_id = Column(Integer, ForeignKey(Link.id))
    link = relationship(Link)
    def __repr__(self):
        return '<DocLink id={} link={}>'.format(self.id, self.link)
 
def setup():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    doc = Doc(doc_links=[DocLink(link=Link())])
    session.add(doc)
    session.commit()
    assert doc.doc_links[0].link is not None
    return session

def test1():
    session = setup()
    doc_link = session.query(DocLink).first()
    assert doc_link.link is not None
    doc_link = session.merge(DocLink(id=doc_link.id,
                                     doc=doc_link.doc,
                                     link=None))
    assert doc_link.link is None, doc_link
    session.commit()
    assert doc_link.link is None, doc_link
 
def test2():
    # store with link_id=None
    session = setup()
    doc = session.query(Doc).first()
    assert doc.doc_links[0].link is not None
    link_id = doc.doc_links[0].id
    doc.doc_links = [DocLink(id=link_id, link_id=None)]
    assert doc.doc_links[0].link is None, doc
    session.commit()
    doc = session.query(Doc).first()
    assert doc.doc_links[0].link is None, doc

def test3():
    # store with link=None
    session = setup()
    doc = session.query(Doc).first()
    assert doc.doc_links[0].link is not None
    link_id = doc.doc_links[0].id
    doc.doc_links = [DocLink(id=link_id, link=None)]
    assert doc.doc_links[0].link is None, doc
    session.commit()
    doc = session.query(Doc).first()
    assert doc.doc_links[0].link is None, doc
 
def test4():
    # store with link=None
    session = setup()
    doc = session.query(Doc).first()
    assert doc.doc_links[0].link is not None
    doc.doc_links[0].link = None
    session.commit()
    assert doc.doc_links[0].link is None, doc
    link = session.query(Link).first()
    assert link is not None
    link_id = doc.doc_links[0].id
    doc.doc_links = [DocLink(id=link_id, link=link)]
    assert doc.doc_links[0].link is not None, doc
    session.commit()
    doc = session.query(Doc).first()
    assert doc.doc_links[0].link is not None, doc

test1()
test2()
test3() # fails
test4()
