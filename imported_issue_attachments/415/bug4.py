import sqlalchemy
from sqlalchemy import *

db = create_engine("mssql://pythonweb:xxxx@./test")
metadata = BoundMetaData(db)

users = Table('users', metadata,
  Column('user_id', Integer, primary_key=True), # Sequence('paj'), 
  Column('user_name', String))
#users.create()

class User(object):
    pass
usermapper = mapper(User, users)

session = create_session()
u = User()
u.user_name='joe'
session.save(u)
session.flush()

print u.user_id
