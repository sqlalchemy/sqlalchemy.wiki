from sqlalchemy import *


db = create_engine('sqlite:///', echo=False)
metadata = BoundMetaData(db)


foo = Table(
    'foo', metadata,
    Column('foo_id', Integer, primary_key=True), 
    Column('x', String)
    )

bar = Table(
    'bar', metadata,
    Column('bar_id', Integer, primary_key=True),
    Column('foo_id', Integer, ForeignKey(foo.c.foo_id)),
    Column('y', String)
    )


class Foo(object):
    def __repr__(self):
        return 'foo instance, x=%s and bar=%s' % (self.x, self.bar)


class Bar(object):
    def __repr__(self):
        return 'bar instance, y=%s' % self.y


barMapper = mapper(Bar, bar)

fooMapper = mapper(
    Foo, foo,
    properties={
        'bar': relation(Bar, lazy=True)
        }
    )


metadata.create_all()
try:
    conn = db.contextual_connect()
    sess = create_session(bind_to=conn)

    # Populate the tables
    i = foo.insert()
    conn.execute(i, foo_id=1, x='x')

    i = bar.insert()
    conn.execute(i, bar_id=1, foo_id=1, y='y')

    # Load the foo instance
    obj = sess.load(Foo, 1)
    print obj

    # Update the bar table
    u = bar.update(bar.c.bar_id == 1)
    conn.execute(u, y = 'yy')

    # Of course obj has not changed
    print obj

    # Now I want to reload the bar attribute, how?
    sess.expire(obj)

    # Not sure if expire is the answer, but here the data is reloaded
    # from the database but the bar attribute is not updated.
    # Moreover I do not understand why also the data for foo is
    # reloaded (and, again, foo instance has not been updated)
    print obj
finally:
    metadata.drop_all()

