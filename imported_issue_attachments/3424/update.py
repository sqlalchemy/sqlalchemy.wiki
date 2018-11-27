from sqlalchemy import *
import logging

engine = create_engine("mssql+pyodbc://testserver")
meta = MetaData(bind=engine)
table = Table("sometable", meta,
    Column("sym", String),
    Column("val", Integer),
    schema="schema" # works without this
)
other = Table("#other", meta,
    Column("sym", String),
    Column("newval", Integer)
)

meta.drop_all()
meta.create_all()
table.insert().execute([{"sym": x} for x in ("foo", "bar", "baz", "foo", "bar")])
other.insert().execute([{"sym": x, "newval": y} for x, y in (("foo", 111), ("bar", 222), ("quux", 333))])

logging.basicConfig(format="%(message)s")
logging.getLogger("sqlalchemy.engine").setLevel(logging.INFO)

# Method 1
table.update().values(val=select([other.c.newval]).where(table.c.sym==other.c.sym).as_scalar()).execute()
#table.update().values(val=select([other.c.newval]).where(text("[schema].sometable.sym")==other.c.sym).as_scalar()).execute()
#engine.execute("UPDATE [schema].sometable SET val=(SELECT [#other].newval FROM [#other] WHERE sometable_1.sym = [#other].sym) FROM [schema].sometable as sometable_1")

# Method 2
#table.update().values(val=other.c.newval).where(table.c.sym==other.c.sym).execute()
#table.update().values(val=other.c.newval).where(text("sometable_1.sym")==other.c.sym).execute()
#engine.execute("UPDATE [schema].sometable SET val=[#other].newval FROM [schema].sometable, [#other] WHERE [schema].sometable.sym = [#other].sym")

# Method 3
#table.update()....?
#engine.execute("UPDATE [schema].sometable SET val=[#other].newval FROM [schema].sometable INNER JOIN [#other] ON [schema].sometable.sym = [#other].sym")

for row in select([table]).execute():
    print row
