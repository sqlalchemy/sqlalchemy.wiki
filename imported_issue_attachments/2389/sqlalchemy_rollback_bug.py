#!/usr/bin/python
import sqlalchemy
import sqlalchemy.orm
import sqlalchemy.ext.declarative
import random
import os

Base = sqlalchemy.ext.declarative.declarative_base()

class Obj(Base):
    __tablename__ = 'test_table'
    pkey = sqlalchemy.Column(sqlalchemy.Integer, primary_key=True, autoincrement=False, nullable=False)

    # Needed for sqlite but not for mysql
    nonnull = sqlalchemy.Column(sqlalchemy.Integer, nullable=False)

url = 'sqlite:///test.sqlite'

e = sqlalchemy.create_engine(url)
s = sqlalchemy.orm.Session(e)

Obj.metadata.create_all(e)

# Break the session
o = Obj()
s.add(o)
o.pkey = 1  # Doesn't really matter
try:
    s.flush()
except (sqlalchemy.exceptions.OperationalError, sqlalchemy.exceptions.IntegrityError), exc:
    print 'Caught exception: %s' % exc
    pass
else:
    print 'oops'
    sys.exit(1)
del o

# Oddly enough, doing expunge_all here doesn't help.  But rollback() does.

# Add an object
o = Obj()
o.pkey = random.randint(0, 10000)
o.nonnull = 1
s.add(o)

#try:
#    s.flush()
#except sqlalchemy.exceptions.InvalidRequestError:
#    pass

print 'Will rollback.  This will commit (!) an object in test_table with pkey %d.' % o.pkey
e.echo = True
s.rollback()
e.echo = False

print 'After rollback, the pkeys in the table are:'
for row in e.execute('SELECT pkey FROM test_table'):
    print '  %d' % row[0]

try:
    os._exit(0)
except:
    print 'os._exit() failed -- falling back to normal exit'
    pass
