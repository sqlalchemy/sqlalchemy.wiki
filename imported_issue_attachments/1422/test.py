from pprint import pprint
from sqlalchemy import create_engine, Table, Column, Integer, String, MetaData, ForeignKey, __version__
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm.session import sessionmaker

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
print u'All records of all()'
pprint(session.query(User).all())
print
print u'First record with all() and limit(1)'
pprint(session.query(User).limit(1).all())
print
print u'First record with first() and limit(1)'
pprint(session.query(User).limit(1).first())
print
print u'First record with one() and limit(1)'
pprint(session.query(User).limit(1).one())
