import pickle

from sqlalchemy import MetaData, create_engine, Column, Integer, ForeignKey, Table, outerjoin
from sqlalchemy.ext import serializer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, column_property, relationship

engine = create_engine('sqlite:///:memory:', echo=True)
session = sessionmaker(bind=engine)()
meta = MetaData()
Base = declarative_base(metadata=meta)


relation = Table('relation', meta,
                 Column('id', Integer, primary_key=True))
table2 = Table('table2', meta,
               Column('id', ForeignKey('relation.id'), primary_key=True))

class TestRelation(Base):
    __table__ = outerjoin(relation, table2)
    id = column_property(relation.c.id, table2.c.id)

class TestModel(Base):
    __tablename__ = 'model'
    id = Column(Integer, primary_key=True)
    relation_id = Column(ForeignKey('relation.id'))
    relation = relationship(TestRelation)

Base.metadata.create_all(engine)


query = session.query(TestModel).filter(TestModel.relation.has())  # NOTE: `.any()` has same issue

pickled_ok = serializer.dumps(query.as_scalar().correlate(), pickle.HIGHEST_PROTOCOL)
unpickled_ok = serializer.loads(pickled_ok, meta, session)  # This goes fine

# But when doing a `str()` cal on `query` first, the same code breaks...
#
# NOTE: a similar pickle/unpickle construct happens in our code without the query being printed
#       or logged (though an (implicit) str conversion might happen somewhere else), this is just
#       an easy method that seems to reproduce the problem.
#
str(query)
pickled_failing = serializer.dumps(query.as_scalar().correlate(), pickle.HIGHEST_PROTOCOL)
unpickled_failing = serializer.loads(pickled_failing, meta, session)  # This now raises an exception
