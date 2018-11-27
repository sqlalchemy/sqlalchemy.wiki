#!/usr/bin/env python3

import os
import pprint

from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.dialects.postgresql import array, ARRAY
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class A(Base):
    __tablename__ = 'a'
    id = Column(Integer, primary_key=True)
    refs = Column(ARRAY(String))

    def __repr__(self):
        return 'A(%d, refs=%s)' % (self.id, ', '.join(self.refs))


class B(Base):
    __tablename__ = 'b'
    id = Column(Integer, primary_key=True)
    ref = Column(String)

    def __repr__(self):
        return 'B(%d, ref=%s)' % (self.id, self.ref)


e = create_engine(os.environ.get('DATABASE_URL'), echo='debug')
e.execute("DROP SCHEMA IF EXISTS public CASCADE")
e.execute("CREATE SCHEMA public")
Base.metadata.create_all(e)

s = Session(e)
s.add_all([
    A(refs=['foo', 'bar']),
    A(refs=['bar', 'baz']),
    B(ref='baz'),
    B(ref='bar'),
    B(ref='foo'),
])
s.commit()


# Basic join with @> works
pprint.pprint(s.query(A, B)
    .outerjoin(B, A.refs.contains(array([B.ref])))
    .all())


# Try to use unnest
x = (text("unnest(a.refs) WITH ORDINALITY")
    .columns(column('unnest', String),
             column('ordinality', Integer))
#    .alias('x')
    )

pprint.pprint(s.query(A, x.c.unnest, x.c.ordinality, B)
    .outerjoin(x, text('TRUE'))
    .outerjoin(B, x.c.unnest == B.ref)
    .order_by(A.id, x.c.ordinality)
    .all())
