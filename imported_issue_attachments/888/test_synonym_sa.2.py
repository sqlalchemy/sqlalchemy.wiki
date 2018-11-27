from sqlalchemy import *
from sqlalchemy.orm import *

metadata = MetaData()

foo_table = Table('foo', metadata,
    Column('id', Integer, primary_key=True),
    Column('email', String(20))
)


class Foo(object):
    def _set_email(self, email):
        Person.email_values.append(email)
        self._email = email

    def _get_email(self):
        Person.email_gets += 1
        return self._email

    email = property(_get_email, _set_email)
    email_values = []
    email_gets = 0

m = mapper(Foo, foo_table)
m.add_property('_email', foo_table.c.email)
m.add_property('email', synonym('_email'))
#m.add_property('email', synonym('_email', map_column=True)) # <--- breaks too

metadata.bind = 'sqlite:///'
metadata.create_all()

session = create_session()

f1 = Foo()
f1.email = "x@y.com"

assert f1.email == 'x@y.com'
print Foo.email_gets
assert Foo.email_gets == 1

f1.email = "x@z.com"

assert Foo.email_values == ['x@y.com', 'x@z.com']

session.save(f1)

session.flush()
session.clear()

f = session.query(Foo).filter_by(email='x@z.com').one()

assert f.email == 'x@z.com'

