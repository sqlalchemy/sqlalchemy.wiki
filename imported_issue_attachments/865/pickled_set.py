#!/usr/bin/env python

from sqlalchemy import *
from sqlalchemy.orm import *
import os
from datetime import datetime, timedelta

engine = create_engine('sqlite://', echo=True)
metadata = MetaData(bind=engine)

sample_table = Table('sample', metadata,
    Column('id', Integer, primary_key=True),
    Column('picklecolumn', PickleType, nullable=False)
    )

metadata.create_all()

class Sample(object):
    pass

mapper(Sample, sample_table)

engine.execute(sample_table.delete())
engine.execute(sample_table.insert(), dict(picklecolumn=set([22, 6, 43, 14, 15, 50, 46, 54, 25, 47, 62])))

Session = sessionmaker(bind=engine, autoflush=True, transactional=True)

def test():
    session = Session()
    record = session.query(Sample).one()
    session.commit()

test()

