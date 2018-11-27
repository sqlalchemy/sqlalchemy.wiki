import sqlalchemy as sql
import sqlalchemy.orm as orm
from sqlalchemy import create_engine
from sqlalchemy.orm import create_session
from sqlalchemy.exceptions import SQLError

from models import User, Host, meta

DEFAULT_PORT = 1995

# models
meta = sql.MetaData()

user_table = sql.Table(
    'user', meta,
    sql.Column('id', sql.Integer, primary_key=True),
    sql.Column('username', sql.Unicode(64), nullable=False),
    sql.Column('host_id', sql.Integer, sql.ForeignKey('host.id'), nullable=False),
    sql.UniqueConstraint('username', 'host_id')
)

host_table = sql.Table(
    'host', meta,
    sql.Column('id', sql.Integer, primary_key=True),
    sql.Column('hostname', sql.Unicode(255), nullable=False),
    sql.Column('port', sql.Integer, nullable=False),
    sql.UniqueConstraint('hostname', 'port')
)


class User(object):
    def __init__(self, username, host=None):
        self.username = username
        self.host = host

orm.mapper(User, user_table)

class Host(object):
    def __init__(self, hostname, port):
        self.hostname = hostname
        self.port = port

orm.mapper(Host, host_table, properties={
    'users': orm.relation(User, backref='host')
})

# test code
engine = create_engine('sqlite://', echo=False)
meta.create_all(bind=engine)
session = create_session(bind=engine)

host = Host('thishost.org', 1234)
session.save(host)
session.flush()

user1 = User('ryan', host)
session.save(user1)
session.flush()

# attempt to re-insert same user,
# raises IntegrityError
try:
    user2 = User('ryan', host)
    session.save(user2)
    session.flush()
except SQLError:
    session.clear()  # this doesn't work
    #session.expunge(user2)  # this works!

user3 = User('joe', host)

# save() attaches both user3 and user2 to session???
session.save(user3)

# Now flush tries to re-insert user2 for some reason,
# wrongly raises IntegrityError
session.flush()



