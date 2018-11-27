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
    Column('score1', Float),
    Column('score2', Float),
)

metadata.bind = 'sqlite:///'
metadata.create_all()

class User(object):
    def __init__(self, name):
        self.name = name

    @property
    def prop_score(self):
        return sum(tag.prop_score for tag in self.tags)

class Tag(object):
    def __init__(self, score1, score2):
        self.score1 = score1
        self.score2 = score2

    @property
    def prop_score(self):
        return self.score1 * self.score2

tag_score = (tags_table.c.score1 * tags_table.c.score2).label('score')

mapper(Tag, tags_table, properties={
    'query_score': column_property(tag_score),
})

user_score = select([func.sum(tags_table.c.score1 *
                              tags_table.c.score2)],
                    tags_table.c.user_id == users_table.c.id) \
                    .as_scalar().label('score')

mapper(User, users_table, properties={
    'tags': relation(Tag, backref='user', lazy=False), 
    'query_score': column_property(user_score),
})

session = create_session()
u1 = User('joe')
t1 = Tag(5.0, 3.0)
t2 = Tag(55.0, 1.0)
u1.tags = [t1, t2]

u2 = User('bar')
t3 = Tag(5.0, 4.0)
t4 = Tag(50.0, 1.0)
t5 = Tag(15.0, 2.0)
u2.tags = [t3, t4, t5]

session.save(u1)
session.save(u2)

session.flush()
session.clear()

for user in session.query(User).all():
    print "===%s===" % user.name
    print "totals: query=%s | property=%s" % (user.query_score, user.prop_score)
    print 
    assert user.query_score == user.prop_score
    for tag in user.tags:
        print "%s * %s => query=%s | property=%s" % (tag.score1, tag.score2, tag.query_score, tag.prop_score)


