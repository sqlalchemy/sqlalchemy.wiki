from sqlalchemy import create_engine
from sqlalchemy import Column, ForeignKey
from sqlalchemy import Integer
from sqlalchemy.orm import sessionmaker

from sqlalchemy.ext.declarative import declarative_base

engine = create_engine('sqlite:///:memory:')
Base = declarative_base()
Base.metadata.bind = engine

class ForeignTable(Base):
    __tablename__ = "foreign_table"
    foreign_id = Column(Integer, primary_key=True)
# no autoload
class QueryTable(Base):
    __tablename__ = "query_table"
    query_id = Column(Integer, primary_key = True)
    foreign_id = Column(Integer, ForeignKey('foreign_table.foreign_id'))

Base.metadata.create_all()

# redefined with autoload; do not need to do this if you use a non-memory
# database -- define with autoload from the start. Comment this out to
# eliminate the error.
class QueryTable(Base):
    __tablename__ = "query_table"
    __table_args__ = {'useexisting' : True, 'autoload' : True}
    query_id = Column(Integer, primary_key = True)
    foreign_id = Column(Integer, ForeignKey('foreign_table.foreign_id'))

Session = sessionmaker(bind=engine)
session = Session()

test_foreign = ForeignTable()
session.add(test_foreign)
session.commit()
test_query = QueryTable()
test_query.foreign_id = test_foreign.foreign_id
session.add(test_query)
session.commit()

problem_query = session.query(QueryTable.foreign_id)
print problem_query
print problem_query.count()
