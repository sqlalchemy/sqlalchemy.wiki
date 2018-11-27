from sqlalchemy import *
meta = BoundMetaData('sqlite://', echo=False)

testable = Table('testable', meta, Column('val', Integer))
meta.create_all()
ins = testable.insert()
map(lambda x: ins.execute(val=x), range(1,4))

# sanity check
result = testable.select().execute()
assert result

stmt = select([func.max(testable.c.val)])  # should break on Sqlite
print
print "SQL:"
print stmt
result = stmt.execute()
row = result.fetchone()

print
print "RowProxy keys:"
print "oops?:", row.keys()
print
