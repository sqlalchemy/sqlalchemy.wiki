from sqlalchemy import engine, schema, orm, types


metadata = schema.MetaData()

test = schema.Table(
    'test', metadata,
    schema.Column('id', types.Integer, primary_key=True),
    schema.Column('x', types.String)
    )


class Test(object):
    def __init__(self, id, x):
        self.id = id
        self.x = x


test_mapper = orm.mapper(Test, test)


def transact(db, f, *args, **kwargs):
    conn = db.connect()
    trans = conn.begin()
    sess = orm.create_session(bind=conn)

    ret = f(conn, sess, *args, **kwargs)

    sess.flush()
    sess.close()
    trans.commit()
    conn.close()

    return ret


def insert(conn, sess):
    obj = Test(0, 'test')
    sess.save(obj)

def select(conn, sess):
    obj = sess.get(test_mapper, 0)

    obj.x = 'x'
    # Do not update the database now
    sess.expunge(obj)

    return obj

def update(conn, sess, obj):
    oldobj = sess.get(test_mapper, 0)
    oldobj.x = obj.x

    sess.save(oldobj)


URL = 'sqlite://'
db = engine.create_engine(URL, echo=False)
metadata.bind = db


try:
    metadata.create_all()

    transact(db, insert)
    obj = transact(db, select)
    transact(db, update, obj)
finally:
    metadata.drop_all()
