#!/usr/bin/env python
# coding: utf-8

import sqlalchemy as sa

# Passes when using sqlite:// as the url
engine = sa.engine.create_engine("postgres://postgresurl", convert_unicode=True)
meta = sa.MetaData()
meta.bind = engine

test_table = sa.Table("test", meta, sa.Column("content", sa.String(50), primary_key=True))
test_table.create()

test_table.insert(dict(content="Murmuļi")).execute()
test_table.insert(dict(content="Vāveres")).execute()
test_table.insert(dict(content="Eži")).execute()


result = test_table.select().execute().fetchall()

for row in result:
	assert isinstance(row["content"], unicode)


result = engine.execute(
	"""
	SELECT content FROM test
	"""
).fetchall()

for row in result:
	assert isinstance(row["content"], unicode)

print "passed"
