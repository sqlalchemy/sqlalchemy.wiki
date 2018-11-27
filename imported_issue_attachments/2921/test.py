import sqlalchemy
from sqlalchemy import orm
from sqlalchemy import ForeignKey, Integer, String, Unicode
from sqlalchemy.dialects import postgres as types
from sqlalchemy.ext import declarative

Base = declarative.declarative_base()

def make_engine(echo=True):
  """Creates and returns a database engine."""
  import credentials
  path = 'postgres://%(user)s:%(pass)s@%(host)s/%(db)s'
  return sqlalchemy.create_engine(path % credentials.credentials, echo=echo)


def Column(*args, **kwds):
  """Utility function to create Columns (nullable False by default)."""
  kwds.setdefault('nullable', False)
  return sqlalchemy.Column(*args, **kwds)


class Child(Base):
  __tablename__ = 'a_child'
  id = Column(Integer, primary_key=True)
  location = Column(Unicode(64))

  def __init__(self, location):
    self.location = location


class Parent(Base):
  __tablename__ = 'a_parent'
  # Table definition
  id = Column(Integer, primary_key=True)
  name = Column(Unicode(64))
  child_id = Column(Integer, ForeignKey('a_child.id'))

  # Relationships
  child = orm.relationship(
      'Child',
      backref=orm.backref('parent', uselist=False),
      cascade='all, delete-orphan',
      single_parent=True)

  def __init__(self, name, initial_location):
    self.name = name
    self.child = Child(initial_location)


if __name__ == '__main__':
  import sys
  engine = make_engine()
  Base.metadata.create_all(engine)
  session = orm.sessionmaker(bind=engine)()

  if len(sys.argv) != 2:
    sys.exit('State either "initial", "break" or "succeed" action.')

  step = sys.argv[1]
  # Create the initial parent
  if step == 'initial':
    parent = Parent('Bob', 'At home')
    session.add(parent)
    session.commit()

  elif step == 'break':
    parent = session.query(Parent).first()
    child = Child('Elsewhere')
    session.add(child)
    parent.child = child # Wrongness happens here
    session.commit()

  elif step == 'succeed':
    parent = session.query(Parent).first()
    child = Child('Somewhere else')
    with session.no_autoflush:
      parent.child = child
    session.commit()

  else:
    print 'bad action'
