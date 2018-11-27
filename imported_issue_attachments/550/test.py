from sqlalchemy import *
from turbogears.database import metadata


task_table = Table('task', metadata,
    Column('taskid', Integer, Sequence('get_task_id'), primary_key=True),
    Column('tasktype', String(32), nullable=False),
    schema='tasklist'
)

engine = create_engine('oracle://tasklist:<password>@<host>:<port>/<sid>')
engine.echo = True
metadata.connect(engine)
metadata.create_all()
