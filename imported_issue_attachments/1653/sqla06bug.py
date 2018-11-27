#!/usr/bin/env python

import elixir
from elixir import *
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.engine.url import URL

DBSession = scoped_session(sessionmaker(
    autoflush=True,
    autocommit=False,
    ))

class Buggy(Entity):
    using_options(tablename='buggy', session=DBSession)

    value = Field(Unicode(100))

strs = [u'hello', u'world']

if __name__=='__main__':
    e = create_engine(
        'postgresql://miv@localhost:5432/miv_ableton',
        pool_size=1)
    elixir.session = DBSession
    elixir.metadata.bind = e
    DBSession.configure(bind=e)
    setup_all()
    create_all()

    q = Buggy.query.filter(Buggy.value.in_(strs))
    q.all()
    q.delete()
