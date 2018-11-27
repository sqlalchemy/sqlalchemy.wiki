from sqlalchemy import create_engine, MetaData, Table, Column, Integer

e = create_engine("sqlite://")
m = MetaData(bind=e)
t = Table("t", m, Column("a", Integer, key="b"))
m.create_all()

e.execute(t.insert().values(b=1))
print [x.b for x in e.execute(t.select())]
