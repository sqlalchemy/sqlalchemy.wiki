from sqlalchemy import *

metadata = MetaData()

users_table = Table('users', metadata, 
    Column('id', Integer, primary_key=True),
    Column('name', String(16)),
)

long_table = Table('this_is_a_very_very_very_very_very_very_very_very_long_table_name', metadata,
    Column('id', Integer, primary_key=True),
    Column('user_id', Integer, ForeignKey("users.id")),
)

metadata.connect('postgres://localhost/test')
metadata.engine.echo = True
metadata.create_all()
metadata.drop_all()
