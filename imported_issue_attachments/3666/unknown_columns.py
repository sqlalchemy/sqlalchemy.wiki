import sqlalchemy as sqla

ExampleTable = sqla.Table(
    'example_table', sqla.MetaData(),
    sqla.Column('known_column', sqla.String)
)
values = [
    {
        'known_column': 'known1',
        'unknown_column': 'unknown1',
    },
    {
        'known_column': 'known2',
        'unknown_column': 'unknown2',
    },
]

engine = sqla.create_engine('sqlite://')
conn = engine.connect()

ExampleTable.create(conn)
try:
    conn.execute(sqla.insert(ExampleTable, values=values[0]))
    raise RuntimeError("(single value): shouldn't hit here")
except sqla.exc.CompileError as err:
    print "Expected fail (single value): %r" % err

try:
    conn.execute(sqla.insert(ExampleTable, values=values))
    raise RuntimeError("(multiple values): shouldn't hit here")
except sqla.exc.CompileError as err:
    print "Expected fail (multiple values): %r" % err
