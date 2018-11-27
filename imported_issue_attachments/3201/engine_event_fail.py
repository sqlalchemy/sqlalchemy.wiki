import sqlalchemy
from sqlalchemy.event import listens_for
from sqlalchemy.engine import Engine

print sqlalchemy.__version__

@listens_for(Engine, 'before_execute', named=True)
def intercept_execute(conn, **kw):
    print conn.engine.url
