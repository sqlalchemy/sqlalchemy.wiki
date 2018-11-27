from sqlalchemy import create_engine, Column, ForeignKey
from sqlalchemy.ext.automap import automap_base

SCHEMA = ["""
CREATE TABLE table_a(
    id INTEGER PRIMARY KEY
);
""", """
CREATE TABLE table_b(
    id INTEGER PRIMARY KEY,
    table_a INTEGER,
    FOREIGN KEY(table_a) REFERENCES table_a(id)
);
"""]

engine = create_engine("sqlite:///:memory:")

connection = engine.connect()

for st in SCHEMA:
    connection.execute(st)

Base = automap_base()

class TableB(Base):
    __tablename__ = 'table_b'
    table_a = Column(ForeignKey('table_a.id'))

Base.prepare(engine, reflect=True)
