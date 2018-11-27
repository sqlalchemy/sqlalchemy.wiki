"""
Test unexecuted Session.query() at import time.
"""

import sqlalchemy
from sqlalchemy import create_engine
from sqlalchemy.orm import scoped_session, sessionmaker

S = scoped_session(sessionmaker())
q = S.query(sqlalchemy.func.max())

def test_session():
    the_engine = create_engine('sqlite://')
    S.configure(bind=the_engine)
    S.execute("SELECT 1")
