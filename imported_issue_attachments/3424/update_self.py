from sqlalchemy import *
import logging

engine = create_engine("mssql+pyodbc://testserver")
meta = MetaData(bind=engine)
table = Table("sometable", meta,
    Column("sym", String),
    Column("val", Integer),
    schema="schema" # works without this
)

meta.drop_all()
meta.create_all()
table.insert().execute([{"sym": x, "val": y} for x, y in
    (("foo", 111), ("bar", 222), ("baz", 333), ("oof", None), ("rab", None))])

logging.basicConfig(format="%(message)s")
logging.getLogger("sqlalchemy.engine").setLevel(logging.INFO)

alias = table.alias()

# don't work:
table.update().values(val=select([alias.c.val]).where(table.c.sym==func.reverse(alias.c.sym)).as_scalar()).where(table.c.val==None).execute()
#table.update().values(val=alias.c.val).where((table.c.sym==func.reverse(alias.c.sym)) & (table.c.val==None)).execute()

# work:
#table.update().values(val=select([alias.c.val]).where(text("[schema].sometable.sym")==func.reverse(alias.c.sym)).as_scalar()).where(table.c.val==None).execute()
#engine.execute("UPDATE [schema].sometable SET val=sometable_1.val FROM [schema].sometable, [schema].sometable AS sometable_1 WHERE [schema].sometable.sym = reverse(sometable_1.sym) AND [schema].sometable.val IS NULL")

for row in select([table]).execute():
    print row
