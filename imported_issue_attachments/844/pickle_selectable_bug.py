import sys
import traceback
from sqlalchemy import engine, schema, sql, orm, types


metadata = schema.MetaData()

test = schema.Table(
    'test', metadata,
    schema.Column('id', types.Integer, primary_key=True),
    schema.Column('data', types.PickleType(mutable=True))
    )


class Test(object):
    def __init__(self, data):
        self.data = data

test_mapper = orm.mapper(Test, test)


def transact(db, f, *args, **kwargs):
    conn = db.connect()
    trans = conn.begin()
    sess = orm.create_session(bind=conn)

    f(conn, sess, *args, **kwargs)

    sess.flush()
    sess.close()
    trans.commit()
    conn.close()


def create(conn, sess):
    now = sql.func.current_timestamp()
    obj = Test(now)

    sess.save(obj)


URL = 'sqlite:///test.db'
db = engine.create_engine(URL)
metadata.bind = db


sys.setrecursionlimit(30)

try:
    metadata.create_all()

    transact(db, create)
finally:
    metadata.drop_all()
