from sqlalchemy import create_engine, MetaData
from sqlalchemy import Table, Column, Integer, Unicode
from sqlalchemy.orm import sessionmaker, mapper

NEW = 0
PUBLISHED = 1
EDITABLE = 2
ARCHIVED = 3

engine = create_engine('sqlite:///:memory:')
metadata = MetaData()

Session = sessionmaker(bind=engine)
session = Session()

user = Table(
    'user', metadata,
    Column('code', Integer, primary_key=True),
    Column('status', Integer, primary_key=True),
    Column('username', Unicode, nullable=False),
    )
metadata.create_all(engine)
  
class User(object):
    def __init__(self, code, status, username):
        self.code = code
        self.status = status
        self.username = username

mapper(User, user)

a_published = User(0, PUBLISHED, u'a')
session.add(a_published)
session.commit()

a_editable = User(0, EDITABLE, u'a')

session.add(a_editable)
session.commit()

a_published.status = ARCHIVED
a_editable.status = PUBLISHED

session.commit()
