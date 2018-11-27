from sqlalchemy import Table, Column, Index, String, MetaData, func, create_engine
from sqlalchemy.types import UserDefinedType, Concatenable
from sqlalchemy.schema import CreateIndex
from sqlalchemy.dialects import postgresql


class tsvector(Concatenable, UserDefinedType):
    def get_col_spec(self, **kw):
        return "tsvector"

    def literal_processor(self, dialect):
        def process(value):
            value = value.replace("'", "''")
            return "'%s'" % value
        return process

m = MetaData()
tbl = Table(
    'testtbl', m,
    Column('col1', tsvector()),
    Column('col2', tsvector()),
    Column('col3', tsvector())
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

e = create_engine("postgresql://scott:tiger@localhost/test", echo=True)
with e.connect() as c:
    t = c.begin()

    try:
        m.create_all(c, checkfirst=False)
    finally:
        t.rollback()
