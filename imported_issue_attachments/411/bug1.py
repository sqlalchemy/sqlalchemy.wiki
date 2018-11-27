from sqlalchemy import *

db = create_engine("mssql://XXXXXX/")
metadata = BoundMetaData(db)

users_table = Table('users', metadata,
  Column('user_id', Integer, primary_key=True))
users_table.create()
