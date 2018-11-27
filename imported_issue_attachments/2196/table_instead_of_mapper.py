from sqlalchemy import *
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship

engine = create_engine('sqlite:///:memory:')
metadata = MetaData(bind=engine)

session = sessionmaker(bind=engine)()

Base = declarative_base(metadata=metadata)

class Simple(Base):
    __tablename__ = "simples"

    number = Column('number', Integer, primary_key=True)

class Referer(Base):
    __tablename__ = "referers"

    comment = Column('comment', Text, primary_key=True)
    number_ref = Column('number', Integer(), ForeignKey('simples.number'))

    number = relationship('simples')

metadata.create_all()

session.query(Referer).first()
