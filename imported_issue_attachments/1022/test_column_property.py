from sqlalchemy import *
from sqlalchemy.orm import *

metadata = MetaData()

users_table = Table('users', metadata, 
    Column('id', Integer, primary_key=True),
    Column('name', String(16)),
    Column('category_id', Integer, ForeignKey("categories.id"))
)

tags_table = Table('tags', metadata,
    Column('id', Integer, primary_key=True),
    Column('user_id', Integer, ForeignKey("users.id")),
    Column('score1', Float),
    Column('score2', Float),
)

categories_table = Table('categories', metadata, 
    Column('id', Integer, primary_key=True),
    Column('name', String(16)),
)

metadata.bind = 'sqlite:///'
metadata.create_all()

class Category(object):
    def __init__(self, name):
        self.name = name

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

tag_score = (tags_table.c.score1 * tags_table.c.score2).label(None)

mapper(Tag, tags_table, properties={
    'query_score': column_property(tag_score),
})

user_score = select([func.sum(tag_score)],
                    tags_table.c.user_id == users_table.c.id) \
                    .as_scalar().label(None)

mapper(User, users_table, properties={
    'tags': relation(Tag, backref='user', lazy=False), 
    'query_score': column_property(user_score),
})

category_score = select([func.avg(user_score)],
                        users_table.c.category_id == categories_table.c.id) \
                       .as_scalar() #.label(None) # <---- works !?!?

mapper(Category, categories_table, properties={
    'users': relation(User, backref='category', lazy=False), 
    'query_score': column_property(category_score),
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

c1 = Category('dummy')
c1.users = [u1, u2]
session.save(c1)
#session.save(u1)
#session.save(u2)

session.flush()
session.clear()

# works
categories = session.query(Category).all()

# fails
category = session.query(Category).one()

