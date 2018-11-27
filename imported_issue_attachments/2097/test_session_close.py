from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import AssertionPool

e = create_engine('sqlite:///', poolclass=AssertionPool)
Session = sessionmaker(bind=e)
session = Session()
session.execute('select 1')
session.close()
session = Session()
session.execute('select 1') # asserts on checked out connection

