from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship, backref
from sqlalchemy.ext.associationproxy import association_proxy
from sqlalchemy.ext.declarative import declarative_base


Base = declarative_base()


class User(Base):
    __tablename__ = 'user'
    id = Column(Integer, primary_key=True)
    name = Column(String(64))

    keywords = association_proxy('user_keywords', 'keyword2')

    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return 'User(%s)' % repr(self.name)


class Keyword(Base):
    __tablename__ = 'keyword'
    id = Column(Integer, primary_key=True)
    word = Column('word', String(64))

    users = association_proxy('links', 'user2')

    def __init__(self, word):
        self.word = word

    def __repr__(self):
        return 'Keyword(%s)' % repr(self.word)


class UserKeyword(Base):
    __tablename__ = 'user_keyword'
    id = Column(Integer, primary_key=True)
    keyword_id = Column(Integer, ForeignKey('keyword.id'))
    user_id = Column(Integer, ForeignKey('user.id'))
    special_key = Column(String(50))

    keyword2 = relationship("Keyword", backref="links")
    user2 = relationship("User", backref="user_keywords")

    def __init__(self, user=None, keyword=None, special_key=None):
        self.user2 = user
        self.keyword2 = keyword
        self.special_key = special_key


user1 = User('log')
user2 = User('me')
k1 = Keyword('new_from_blammo')
k2 = Keyword('its_big')

k1.users.append(user1)

'''
the second one gives an error UNLESS the order of arguments in UserKeyword.__init__ is reversed
-->  def __init__(self, keyword=None, user=None, special_key=None):
'''
user1.keywords.append(k1)

print user1.keywords
print k1.users