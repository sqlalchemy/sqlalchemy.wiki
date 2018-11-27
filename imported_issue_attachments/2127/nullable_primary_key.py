from sqlalchemy import *
from sqlalchemy.orm import *

engine = create_engine("sqlite://")
metadata = MetaData(bind=engine)

t = Table('t', metadata,
    Column('col1', Integer, primary_key=True),
    Column('col2', Integer, primary_key=True, nullable=True),
    Column('col3', String),
    )
t.create()

class Foo(object):
    pass

mapper(Foo, t)

f = Foo()
f.col1, f.col2 = 1, None

s = Session()
s.add(f)
s.commit()

f2 = s.query(Foo).filter_by(col1=1, col2=None).one()

f2.col3 = 'foo'
s.commit()
# -> sqlalchemy.orm.exc.StaleDataError: UPDATE statement on table 't' expected to update 1 row(s); 0 were matched.

s.delete(f2)
s.commit()
# -> sqlalchemy.orm.exc.StaleDataError: DELETE statement on table 't' expected to delete 1 row(s); 0 were matched.

