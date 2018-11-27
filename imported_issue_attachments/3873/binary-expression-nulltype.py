#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sqlalchemy as sa

table = sa.table('test_table', sa.column('id'))

expressions = [
    # BooleanType
    table.c.id == 1,
    table.c.id == "foo",
    table.c.id == object(),
    table.c.id.is_("foo"),

    # NullType, expected BooleanType
    table.c.id.op("<=>")("foo"),
    table.c.id.op("<=>", is_comparison=True)("foo"),

    table.c.id.is_(True),
    table.c.id.isnot(True),

    # Not sure what to expect. I guess also BooleanType,
    # though may depend on dialect?
    table.c.id == None,
    table.c.id.is_(None),
    table.c.id.isnot(None),
]

for expr in expressions:
    print type(expr), type(expr.type), expr.compile()
