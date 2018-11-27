from sqlalchemy import *

meta = DynamicMetaData()
engine = create_engine('sqlite:///:memory:', echo=True)

a_table = Table("a", meta,
        Column("id", Integer(), primary_key=True),
        Column("fui", String()),
        Column("b", Integer(), ForeignKey("a.id")),
    )

class a(object): 
    def __init__(self, fui):
        self.fui = fui

mapper(a, a_table, properties={
    'foo': relation(a, remote_side=[a_table.c.id], post_update=True),
})

meta.connect(engine)
meta.create_all()
session = create_session(bind_to=engine)

f1 = a("f1")
f1.foo = f1

session.save(f1)
session.flush()

f2 = a("f2")
f2.foo = f1
session.save(f2)
session.flush()
