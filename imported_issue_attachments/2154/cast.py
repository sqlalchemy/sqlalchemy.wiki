#!/usr/bin/env python

"""
cast.py - trigger an exception using cast() with SQLite

usage: python cast.py <url>

examples:
    python cast.py 'sqlite:///:memory:'
    python cast.py 'postgresql+psycopg2://test:test@127.0.0.1/test'
"""

import sys
from datetime import datetime

from sqlalchemy.orm import sessionmaker
from sqlalchemy import MetaData, Table, Column, DateTime, create_engine
from sqlalchemy.sql.expression import cast
from sqlalchemy.sql import func

metadata = MetaData()

test_table = Table("test", metadata,
    Column("sometime", DateTime),
)

if len(sys.argv) < 2:
    print __doc__
    sys.exit(1)

url = sys.argv[1]
engine = create_engine(url, echo=True)
session = sessionmaker(bind=engine)()

metadata.create_all(bind=session.bind)

values = [
    { test_table.c.sometime: datetime(2011, 1, 1) },
    { test_table.c.sometime: datetime(2010, 1, 1) },
]

for value in values:
    session.execute(test_table.insert(values=value))

session.commit()

mintime = session.query(cast(func.min(test_table.c.sometime), DateTime)).one()

print mintime
