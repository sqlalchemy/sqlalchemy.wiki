#!/usr/bin/env python

from sqlalchemy import *
from sqlalchemy.orm import *
import os

engine = create_engine('postgres://username@localhost/database')
metadata = MetaData(bind=engine)

sample_table = Table('sample', metadata,
    Column('id', Integer, primary_key=True),
    Column('picklecolumn', PickleType, nullable=False)
    )

metadata.create_all()

class Sample(object):
    pass

mapper(Sample, sample_table)

engine.execute(sample_table.insert(), dict(picklecolumn=range(100)))

Session = sessionmaker(bind=engine, autoflush=True, transactional=True)

counter = 0
while True:
    try:
        session = Session()
        record = session.query(Sample).first()
        record.picklecolumn[0] = counter
        counter += 1
        session.commit()
    finally:
        session.clear()
        del session

conn.close()
