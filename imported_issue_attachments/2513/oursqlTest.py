from sqlalchemy import create_engine
engine = create_engine('mysql+oursql://user:pass@127.0.0.1/test')


from sqlalchemy import Table, Column, Integer, String, MetaData, ForeignKey
metadata = MetaData()
users = Table('users', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String),
    Column('fullname', String),
)
addresses = Table('addresses', metadata,
 Column('id', Integer, primary_key=True),
 Column('user_id', None, ForeignKey('users.id')),
 Column('email_address', String, nullable=False)
)

metadata.create_all(engine)
conn = engine.connect()

ins = users.insert().values(name='jack', fullname='Jack Jones')
conn.execute(ins)
ins = users.insert()
conn.execute(ins, id=2, name='wendy', fullname='Wendy Williams')

conn.execute(addresses.insert(), [
   {'user_id': 1, 'email_address' : 'jack@yahoo.com'},
   {'user_id': 1, 'email_address' : 'jack@msn.com'},
   {'user_id': 2, 'email_address' : 'www@www.org'},
   {'user_id': 2, 'email_address' : 'wendy@aol.com'},
])

