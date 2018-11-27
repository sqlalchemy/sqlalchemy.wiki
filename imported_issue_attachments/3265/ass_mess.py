from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship, backref

from sqlalchemy.ext.associationproxy import association_proxy
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class User(Base):
    __tablename__ = 'user'
    id = Column(Integer, primary_key=True)
    name = Column(String(64))

    # association proxy of "user_keywords" collection
    # to "keyword" attribute
    keywords = association_proxy('user_keywords', 'keyword')

    def __init__(self, name):
        self.name = name

class UserKeyword(Base):
    __tablename__ = 'user_keyword'
    user_id = Column(Integer, ForeignKey('user.id'), primary_key=True)
    keyword_id = Column(Integer, ForeignKey('keyword.id'), primary_key=True)
    special_key = Column(String(50))

    # bidirectional attribute/collection of "user"/"user_keywords"
    user = relationship(User,
                backref=backref("user_keywords",
                                cascade="all, delete-orphan",
                                collection_class=set)
            )

    # reference to the "Keyword" object
    keyword = relationship("Keyword")

    def __init__(self, keyword=None, user=None, special_key=None):
        self.user = user
        self.keyword = keyword
        self.special_key = special_key

class Keyword(Base):
    __tablename__ = 'keyword'
    id = Column(Integer, primary_key=True)
    keyword = Column('keyword', String(64))

    def __init__(self, keyword):
        self.keyword = keyword

    def __repr__(self):
        return 'Keyword(%s)' % repr(self.keyword)


a = User('foo')
b = User('bar')
set_0 = set()
set_a = a.keywords
set_b = b.keywords

print 'set_0: %r' % set_0
print 'set_a: %r' % set_a
print 'set_b: %r' % set_b

print '(set_a == set_a) == %r?' % (set_a == set_a)  # ass. set vs self
print '(set_a == set_b) == %r?' % (set_a == set_b)  # ass. set vs ass.set
print '(set_a == set_0) == %r' % (set_a == set_0)  # ass. set vs set
print '(set_0 == set_a) == %r' % (set_0 == set_a)  # set vs ass.set

# Proposed fix:
print 'Patching _AssociationSet.__eq__'
from sqlalchemy.ext.associationproxy import _AssociationSet
_AssociationSet.__eq__ = lambda self, other: other == set(self)

print '(set_a == set_a) == %r' % (set_a == set_a)  # ass. set vs self
print '(set_a == set_b) == %r' % (set_a == set_b)  # ass. set vs ass.set
print '(set_a == set_0) == %r' % (set_a == set_0)  # ass. set vs set
print '(set_0 == set_a) == %r' % (set_0 == set_a)  # set vs ass.set
