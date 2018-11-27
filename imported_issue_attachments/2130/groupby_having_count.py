from sqlalchemy import *
from sqlalchemy.orm import *

engine = create_engine("sqlite://", echo=True)
metadata = MetaData(bind=engine)
Session = sessionmaker(bind=engine)

t = Table('t', metadata,
    Column('col1', Integer, primary_key=True),
    Column('col2', Integer),
    )
t.create()

class Foo(object):
    pass

mapper(Foo, t)
session = Session()

# This is fine:
q = session.query(Foo).group_by(Foo.col2).having(func.count(Foo.col2) > 0)

# This creates an extra HAVING statement in the outer query for no reason,
# and consequently raises a sqlalchemy.exc.OperationalError.
q.count()
