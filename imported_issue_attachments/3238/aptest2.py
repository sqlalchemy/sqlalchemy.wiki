from sqlalchemy import Column, Integer, String, ForeignKey, create_engine
from sqlalchemy.orm import relationship, backref, sessionmaker, Session
from sqlalchemy.ext.associationproxy import association_proxy
from sqlalchemy.ext.declarative import declarative_base

engine = create_engine("postgresql://bkoz:bkoz@localhost:5432/ap2", echo=False)
Session = sessionmaker(bind=engine)
session = Session()

Base = declarative_base()

class User(Base):
    __tablename__ = 'user'
    id = Column(Integer, primary_key=True)
    name = Column(String)

    keywords = relationship("Keyword", secondary="user_keyword", backref="users", lazy=False)

    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return 'User(%s)' % repr(self.name)


class Keyword(Base):
    __tablename__ = 'keyword'
    id = Column(Integer, primary_key=True)
    word = Column('word', String)

    def __init__(self, word):
        self.word = word

    def __repr__(self):
        return 'Keyword(%s)' % repr(self.word)


class UserKeyword(Base):
    __tablename__ = 'user_keyword'
    id = Column(Integer, primary_key=True)
    keyword_id = Column(Integer, ForeignKey('keyword.id'))
    user_id = Column(Integer, ForeignKey('user.id'))
    special_key = Column(String)

    keyword2 = relationship("Keyword", backref="links")
    user2 = relationship("User", backref="user_keywords")

    def __init__(self, user=None, keyword=None, special_key="created"):
        self.user2 = user
        self.keyword2 = keyword
        self.special_key = special_key

    def __repr__(self):
        return 'UK %s (%s)--(%s)' % (self.special_key, self.keyword2, self.user2)


#Base.metadata.create_all(engine)

user1 = User('log')
user2 = User('me')
k1 = Keyword('new_from_blammo')
k2 = Keyword('its_big')


def scenario1():
    # object gets appended to the list, but the association is not created
    print "---- scenario 1"
    k1.users.append(user1)

def scenario2():
    # association object is explicitly created, but the m2m attribute is empty
    print "---- scenario 2"
    uk = UserKeyword(user=user1, keyword=k1)

def scenario3():
    # both associations and attributes are updated, but association object's __init__ is not called
    print "---- scenario 3"
    k1.users.append(user1)
    session.add_all([user1, user2, k1, k2])
    session.commit()

def scenario4():
    # both association and attributes are updated, and correct default is used from __init__
    print "---- scenario 4"
    uk = UserKeyword(user=user1, keyword=k1)
    session.add_all([user1, user2, k1, k2])
    session.commit()


scenario4()
print user1.keywords
print user1.user_keywords