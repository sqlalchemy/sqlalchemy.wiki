from sqlalchemy import Table, Column, Index, Text, MetaData, func, create_engine
from sqlalchemy.schema import CreateIndex
from sqlalchemy.dialects import postgresql


m = MetaData()
tbl = Table(
    'testtbl', m,
    Column('col1', Text()),
    Column('col2', Text()),
    Column('col3', Text())
)

idx = Index(
    'trgm_idx',
    tbl.c.col3,
    (
        func.coalesce(tbl.c.col1, '') + ' ' +
        func.coalesce(tbl.c.col2, '')
    ).label('foo'),
    postgresql_ops={
        'foo': 'gist_trgm_ops',
    },
    postgresql_using='gist'
)


sql = str(CreateIndex(idx).compile(dialect=postgresql.dialect()))
print(sql)
assert sql == (
    "CREATE INDEX trgm_idx ON testtbl "
    "USING gist (col3, (coalesce(col1, '') || ' ' || "
    "coalesce(col2, '')) gist_trgm_ops)"
)

e = create_engine("postgresql:///pytest", echo=True)
with e.connect() as c:
    t = c.begin()

    try:
        m.create_all(c, checkfirst=False)
    finally:
        t.rollback()
