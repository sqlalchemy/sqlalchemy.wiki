import csv
import collections
from StringIO import StringIO

from sqlalchemy import *

metadata = MetaData()
metadata.bind = 'sqlite://'
users = Table('users', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String(40)),
)
users.create()

users.insert().execute(name='Test')
row = users.select().execute().fetchone()

assert isinstance(row, collections.Sequence)

# test that it also passes the C PySequenceCheck
s = StringIO()
writer = csv.writer(s)
writer.writerow(row)
assert s.getvalue().strip() == '1,Test'
