from sqlalchemy import *
from sqlalchemy.orm import *

metadata = MetaData()

users_table = Table('users', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String(16))
)

tags_table = Table('tags', metadata,
    Column('id', Integer, primary_key=True),
    Column('user_id', Integer, ForeignKey("users.id")),
    Column('score', Float),
)

engine = create_engine('sqlite:///')
metadata.bind = engine
metadata.create_all()

class User(object):
    def __init__(self, name):
        self.name = name

class Tag(object):
    def __init__(self, score):
        self.score = score

mapper(Tag, tags_table)
user_score = select([func.sum(Tag.score)],
                    tags_table.c.user_id == users_table.c.id).as_scalar()

mapper(User, users_table, properties={
    'tags': relation(Tag, backref='user', lazy=False),
    'score': column_property(user_score),
})

session = create_session()

# test data
u1 = User('joe')
t1 = Tag(5.0)
t2 = Tag(55.0)
u1.tags = [t1, t2]

u2 = User('bar')
t3 = Tag(4.0)
t4 = Tag(50.0)
t5 = Tag(15.0)
u2.tags = [t3, t4, t5]

session.add_all([u1, u2])
session.flush()
session.expunge_all()


# let's go for the test
metadata.bind.echo = True
# uncomment to make it work
# session.bind = engine
print session.query(func.sum(User.score)).scalar()

