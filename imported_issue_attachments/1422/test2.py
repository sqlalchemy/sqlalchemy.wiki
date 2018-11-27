from pprint import pprint
from sqlalchemy import create_engine, Table, Column, Integer, String, MetaData, ForeignKey, __version__
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm.exc import MultipleResultsFound
from sqlalchemy.orm.session import sessionmaker
from traceback import print_exc

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    name = Column(String)
    fullname = Column(String)
    password = Column(String)

    def __init__(self, name, fullname, password):
        self.name = name
        self.fullname = fullname
        self.password = password

    def __repr__(self):
        return "<User('%s','%s', '%s')>" % (self.name, self.fullname, self.password)

engine = create_engine('sqlite:///:memory:', echo=True)
metadata = Base.metadata
metadata.create_all(engine)
Session = sessionmaker(bind=engine)

session = Session()
user_list = (
    User(u'User1', u'User1', u'test'),
    User(u'User2', u'User2', u'test'),
    User(u'User3', u'User3', u'test')
)
for user in user_list:
    session.add(user)
session.commit()

print __version__
print
print u'===> Apply one() to unfiltered query (3 row resultset)'
try:
    pprint(session.query(User).one())
except MultipleResultsFound:
    print_exc()
print
print u'===> Apply one() to filtered (by PK) query (1 row resultset)'
pprint(session.query(User).filter(User.id == 1).one())
print
print u'===> Apply one() to filtered (by fullname) query (3 row resultset)'
try:
    pprint(session.query(User).filter(User.fullname.like('User%')).one())
except MultipleResultsFound:
    print_exc()
