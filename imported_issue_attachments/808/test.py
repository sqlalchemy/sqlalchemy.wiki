
from sqlalchemy import create_engine, MetaData, Table, Column, Boolean


engine = create_engine('sqlite:///:memory:')
meta = MetaData(bind=engine)
test = Table('test',meta,
		Column('test', Boolean),
	)
meta.create_all()
meta = None
meta = MetaData(bind=engine,reflect=True)

