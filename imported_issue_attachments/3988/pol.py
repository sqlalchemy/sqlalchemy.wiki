from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Content(Base):
    __tablename__ = "content"

    id = Column(Integer, primary_key=True)
    type_name = Column(String(50), nullable=False)

    __mapper_args__ = {
        'polymorphic_on': type_name
    }


class Country(Base):
    __tablename__ = "country"

    iso = Column(String(2), primary_key=True)
    name = Column(String(50), nullable=False)

    def __init__(self, iso, name):
        self.iso = iso
        self.name = name


class Document(Content):
    __tablename__ = "document"

    content_id = Column(Integer, ForeignKey('content.id'), primary_key=True)
    name = Column(String(50), nullable=False)

    __mapper_args__ = {
        'polymorphic_identity': 'document',
    }

    def __init__(self, name):
        self.name = name


class Event(Content):
    __tablename__ = "event"

    content_id = Column(Integer, ForeignKey('content.id'), primary_key=True)
    name = Column(String(50), nullable=False)
    country_iso = Column(String(2), ForeignKey('country.iso'), nullable=False)

    country = relationship(
        Country,
        innerjoin=True,
        uselist=False,
        backref='events',
        lazy='joined'
    )

    __mapper_args__ = {
        'polymorphic_identity': 'event',
    }

    def __init__(self, name, country_iso):
        self.name = name
        self.country_iso = country_iso

e = create_engine("sqlite://", echo=True)

Base.metadata.create_all(e)

s = Session(e)

s.add(Country('be', 'Belgium'))
s.add(Country('fr', 'France'))

s.add(Event('Event1', 'be'))
s.add(Event('Event2', 'fr'))
s.add(Event('Event3', 'be'))
s.add(Event('Event4', 'be'))
s.add(Event('Event5', 'be'))

s.add(Document('Doc1'))
s.add(Document('Doc2'))

s.commit()

e = with_polymorphic(Content, [Document, Event])

print(len(s.query(e).all()))  # wrong, outputs "5" instead of "7"
