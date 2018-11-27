from sqlalchemy import *

engine = create_engine('sqlite:///:memory:', echo=True)

metadata = MetaData()

test_case = Table('test', metadata, Column('id', Integer, primary_key=True), Column('title', String(100)))

class TestCase(object):
	def __init__(self, title):
		self.title = title
	def __repr__(self):
		return "<TestCase('%s', '%s')>" % (self.id, self.title)

mapper(TestCase, test_case)

# database should be empty, docs say .one raises exception if there is more than one, not none

Session = sessionmaker(bind=engine, autoflush=True, transactional=True)

test = Session.query(TestCase).filter(TestCase.title=='mytitle').one()
