from sqlalchemy import create_engine
from sqlalchemy import Table, Column, Integer, String, MetaData
from sqlalchemy.orm import mapper, sessionmaker

engine = create_engine('sqlite:///', echo=True)

metadata = MetaData()

task_table = Table('tasks', metadata,
	Column('id', Integer, primary_key=True),
	Column('title', String),
	Column('version_column', Integer, nullable=False),
	Column('dc', String(10), nullable=False),
	Column('something', String(100))
)

metadata.create_all(engine)

class Task(object):
	def __init__(self, title):
		self.title = title

class Subtask(Task):
	def __init__(self, title, something):
		Task.__init__(self, title)
		self.something = something

task_mapper = mapper(Task,task_table, polymorphic_on=task_table.c.dc, polymorphic_identity='task',version_id_col=task_table.c.version_column)
mapper(Subtask, inherits=task_mapper, polymorphic_identity='subtask')

Session = sessionmaker(bind=engine, autoflush=True, transactional=True)
s = Session()

t=Task('a')
s.save(t)
s.commit() # Good

t.title='saveme'
s.commit() # Also good

t2=Task('b','c')
s.save(t2)
s.commit() # Fail
t2.version_column=1
s.commit() # Okay, handle version manually

t2.something='else'
s.commit() # Fail again

