
"""Test."""

import sqlalchemy as sa
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import create_engine
from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import ProgrammingError

Base = declarative_base()


class TestJSON_1(Base):
    __tablename__ = 'test_json_1'

    pk = sa.Column(sa.Integer, primary_key=True)
    js = sa.Column(sa.JSON().with_variant(
        postgresql.JSONB(), 'postgresql'),)


class TestJSON_2(Base):
    __tablename__ = 'test_json_2'

    pk = sa.Column(sa.Integer, primary_key=True)
    js = sa.Column(sa.JSON())


engine = create_engine('postgresql+psycopg2://postgres:postgres@localhost/fuu')
engine2 = create_engine('mysql+pymysql://root:root@localhost:3306/fuu')


def get_session(engine, table):
    """Init."""
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    session.add(table(pk=1, js={'foo': {'bar': 1}}))
    session.add(table(pk=2, js={'baz': 2}))
    session.add(table(pk=3, js={'hello': 'world'}))
    session.commit()

    result = session.query(table).filter(
        table.js['hello'] == 'world').first()

    session.close()

    return result

result = get_session(engine, TestJSON_1)
assert result.pk == 3
print("it works")

try:
    result = get_session(engine, TestJSON_2)
except ProgrammingError:
    print("query error")

result = get_session(engine2, TestJSON_1)
assert result is None
print("it DOESN'T works")

result = get_session(engine2, TestJSON_2)
assert result.pk == 3
print("it works")
