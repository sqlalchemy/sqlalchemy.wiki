#! /usr/bin/env python
# -*- coding: utf-8 -*-
import os

from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.ext.mutable import MutableDict
from sqlalchemy.orm import sessionmaker
from sqlalchemy import (
    Column,
    Integer,
    Boolean,
    create_engine,
    select,
    __version__
)
from sqlalchemy.schema import MetaData

DB_URL = os.getenv('DATABASE_URL')
assert DB_URL

engine = create_engine(DB_URL)

Session = sessionmaker(bind=engine)

metadata = MetaData(bind=engine)

Base = declarative_base(bind=engine, metadata=metadata)


class Test(Base):
    __tablename__ = 'test'

    id = Column(Integer, primary_key=True)

    attributes = Column(
        MutableDict.as_mutable(JSONB),
        default=MutableDict,
        nullable=False
    )

TEST_T = Test.__table__


def test():
    metadata.create_all()

    session = Session()

    t = Test()
    t.attributes = {'flag': True}
    session.add(t)
    session.flush()
    t_id = t.id

    session.commit()

    orm_q = session.query(Test).filter(
        Test.attributes['flag'].cast(Boolean) == True
    )

    core_q = select(
        [
            TEST_T.c.id,
            TEST_T.c.attributes
        ]
    ).where(
        TEST_T.c.attributes['flag'].cast(Boolean) == True
    )

    print 'SQLAlchemy', __version__
    print 'ORM:', orm_q
    print 'Core:', core_q

    results = list(orm_q.all())
    assert results

    results = list(session.execute(core_q))
    assert results


if __name__ == '__main__':
    test()
