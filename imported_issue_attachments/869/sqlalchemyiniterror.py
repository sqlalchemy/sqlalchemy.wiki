from sqlalchemy import *
from sqlalchemy.orm import *

metadata = MetaData()

roles = Table('roles', metadata,
    Column('role_id', Integer, primary_key=True),
    Column('name', Unicode, nullable=False)
)

users = Table('users', metadata,
    Column('user_id', Integer, primary_key=True),
    Column('role_id', Integer, ForeignKey('roles.role_id'), nullable=False),
    Column('username', Unicode, nullable=False)
)

class Role(object):
    def __init__(self, name):
        self.name = name

class User(object):
    def __init__(self, username):
        self.username = username
        self.role = Role.query.order_by(roles.c.role_id).first()

engine = create_engine('sqlite:///', echo=True)
metadata.create_all(engine)
Session = scoped_session(sessionmaker(autoflush=True, transactional=True, bind=engine))

mapper = Session.mapper

mapper(Role, roles)

mapper(User, users, properties={
    'role': relation(Role)
})

default_role = Role(u'Default')

bob = User(u'Bob')