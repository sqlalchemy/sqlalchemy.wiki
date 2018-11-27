from sqlalchemy import create_engine, MetaData, Table, Column, Integer

e = create_engine("sqlite://", echo=True)
m = MetaData(bind=e)
t = Table("t", m,
    Column("a", Integer))
m.create_all()

e.execute(t.update().values(a=1, b=2))
