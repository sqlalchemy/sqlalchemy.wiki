from sqlalchemy import *


db = create_engine('sqlite:///')
metadata = BoundMetaData(db)

base = Table(
    'base', metadata,
    Column('uid', String, primary_key=True), 
    Column('x', String)
    )

derived = Table(
    'derived', metadata,
    Column('uid', String, ForeignKey(base.c.uid), primary_key=True),
    Column('y', String)
    )

derivedII = Table(
    'derivedII', metadata,
    Column('uid', String, ForeignKey(base.c.uid), primary_key=True),
    Column('z', String)
    )

comments = Table(
    'comments', metadata,
    Column('id', Integer, primary_key=True),
    Column('uid', String, ForeignKey(base.c.uid)),
    Column('comment', String)
    )


class Base(object):
    def __init__(self, uid, x):
        self.uid = uid
        self.x = x

class Derived(Base):
    def __init__(self, uid, x, y):
        self.uid = uid
        self.x = x
        self.y = y

class DerivedII(Base):
    def __init__(self, uid, x, z):
        self.uid = uid
        self.x = x
        self.z = z

class Comment(object):
    def __init__(self, uid, comment):
        self.uid = uid
        self.comment = comment


commentMapper = mapper(Comment, comments)

baseMapper = mapper(
    Base, base,
        properties={
        'comments': relation(
            Comment, lazy=False, cascade='all, delete-orphan'
            )
        }
    )

derivedMapper = mapper(Derived, derived, inherits=baseMapper)
derivedIIMapper = mapper(DerivedII, derivedII, inherits=baseMapper)


def transact(f):
    def _wrap(*args, **kwargs):
        def _job(conn, *args, **kwargs):
            sess = create_session(bind_to=db)

            try:
                ret = f(conn, sess, *args, **kwargs)
                sess.flush()
                sess.close()

                return ret
            except:
                sess.close()
                raise
                
        return db.transaction(_job, None, *args, **kwargs)
        
    _wrap.__name__ = f.__name__
    return _wrap


@transact
def create(conn, sess, klass, id, *args):
    o = klass(id, *args)
    o.comments = [Comment(id, 'comment')]
    sess.save(o)

@transact
def load(conn, sess, klass, id):
    return sess.load(klass, id)

@transact
def view(conn, sess, o):
    print o.x
    print [c.comment for c in o.comments]


metadata.create_all()
try:
    create(Derived, 1, 'x', 'y')
    create(DerivedII, 2, 'xx', 'z')

    o = load(Derived, 1)
    view(o)

    o = load(DerivedII, 2)
    view(o)
finally:
    metadata.drop_all()
