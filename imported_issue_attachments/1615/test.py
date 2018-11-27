from sqlalchemy import * 
import threading  
from sqlalchemy.pool import StaticPool
import sqlite3

threads = []
db = create_engine('sqlite://', poolclass=StaticPool, connect_args={'check_same_thread':False})
#db = create_engine('sqlite:////tmp/test.db')

db.echo = False 

metadata = MetaData(db)

users = Table('users', metadata, Column('user_id', Integer, primary_key=True), Column('name', String(40)), Column('age', Integer), Column('password', String), ) 
users.create()

i = users.insert() 
i.execute(name='Mary', age=30, password='secret') 
i.execute({'name': 'John', 'age': 42}, {'name': 'Susan', 'age': 57}, {'name': 'Carl', 'age': 33})

s = users.select() 
rs = s.execute()

row = rs.fetchone() 
print 'Id:', row[0] 
print 'Name:', row['name'] 
print 'Age:', row.age 
print 'Password:', row[users.c.password]

for row in rs: 
    print row.name, 'is', row.age, 'years old'

def threadtest(): 
    global users 
    s = users.select() 
    rs = s.execute()

    row = rs.fetchone() 
    print 'Id:', row[0] 
    print 'Name:', row['name'] 
    print 'Age:', row.age 
    print 'Password:', row[users.c.password]

t = threading.Thread(target = threadtest) 
threads.append(t)

for t in threads:
    t.start()

for t in threads: 
    t.join() 
