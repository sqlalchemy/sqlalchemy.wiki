from sqlalchemy import create_engine, Table, Column, MetaData
from sqlalchemy import Integer, Unicode


engine = create_engine('sqlite:///')
metadata = MetaData()
metadata.bind = engine

table = Table("test", metadata,
        Column('id', Integer, primary_key=True),
        Column('name', Unicode))
table.create()
clause = table.select().as_scalar()


query = table.select().with_only_columns([clause])
engine.execute(query)


