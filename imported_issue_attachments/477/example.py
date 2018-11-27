import psycopg2
import psycopg2.extensions as pe
import sqlalchemy as sa

engine = sa.create_engine('postgres://test:test@localhost/test',
                          echo=True,
                          poolclass=sa.pool.SingletonThreadPool)

meta = sa.BoundMetaData(engine)

users = sa.Table('users', meta,
                 sa.Column('name', sa.String(40), primary_key=True))

class User(object):
    pass
sa.mapper(User, users)

session = sa.create_session()

meta.drop_all()
meta.create_all()

con = meta.engine.connection_provider.get_connection()

assert con.isolation_level != pe.ISOLATION_LEVEL_AUTOCOMMIT # False
assert con.isolation_level == pe.ISOLATION_LEVEL_READ_COMMITTED # True

con.commit() # make sure we're outside of a transaction

# in default isolation level
list(users.select().execute()) # BEGIN...
list(users.select().execute()) # no BEGIN

# in a transaction now, inserts will succeed
steve = User()
steve.name = 'steve'
session.save(steve)
session.flush()

# the same behavior shows when using raw cursors
cursor = con.cursor()
cursor.execute("SELECT * FROM users") # BEGIN
cursor.execute("SELECT * FROM users") # no BEGIN

con.rollback() # make sure we're outside of a transaction

con.set_isolation_level(pe.ISOLATION_LEVEL_AUTOCOMMIT)
assert con.isolation_level == pe.ISOLATION_LEVEL_AUTOCOMMIT # True
assert con.isolation_level != pe.ISOLATION_LEVEL_READ_COMMITTED # False

# in autocommit isolation level
list(users.select().execute()) # no BEGIN
list(users.select().execute()) # no BEGIN

# still using the same cursor
con.rollback()
cursor.execute("SELECT * FROM users") # no BEGIN
cursor.execute("SELECT * FROM users") # no BEGIN

# now we're in autocommit... COMMIT is sent but 'dave' is still saved,
# since no transaction was started
dave = User()
dave.name = 'dave'
bad = User()
session.save(dave)
session.save(bad)
try:
    session.flush()
except sa.exceptions.SQLError, e:
    print e
assert [u.name for u in users.select().execute()] == ['steve', 'dave']

# but we can do totally manual transactions

cursor = con.cursor()
cursor.execute('BEGIN')
cursor.execute("INSERT INTO users (name) VALUES ('tom')")
try:
    cursor.execute("INSERT INTO users (name) VALUES(NULL)")
except psycopg2.IntegrityError, e:
    print e
cursor.execute('COMMIT')
assert [u.name for u in users.select().execute()] == ['steve', 'dave']
