## PGValues

This recipe produces a Postgresql `VALUES` construct.


    #!python
    from sqlalchemy import *
    from sqlalchemy.ext.compiler import compiles
    from sqlalchemy.sql.expression import FromClause
    from sqlalchemy.sql import table, column
    from sqlalchemy.types import NullType

    class values(FromClause):
        def __init__(self, columns, *args, **kw):
            self._column_args = columns
            self.list = args
            self.alias_name = kw.pop('alias_name', None)

        def _populate_column_collection(self):
            self._columns.update(
                (c.name, c) for c in self._column_args
            )

    @compiles(values)
    def compile_values(element, compiler, asfrom=False, **kw):
        columns = element.columns
        v = "VALUES %s" % ", ".join(
            "(%s)" % ", ".join(
                    compiler.render_literal_value(elem, column.type)
                    for elem, column in zip(tup, columns))
            for tup in element.list
        )
        if asfrom:
            if element.alias_name:
                v = "(%s) AS %s (%s)" % (v, element.alias_name, (", ".join(c.name for c in element.columns)))
            else:
                v = "(%s)" % v
        return v

    if __name__ == '__main__':
        t1 = table('t1', column('a'), column('b'))
        t2 = values(
                [column('x', Integer), column('y', Integer)],
                (1, 0.5), (2, -0.5), alias_name='weights')
        print select([t1, t2]).select_from(t1.join(t2, t1.c.a==t2.c.x))

renders:


    SELECT t1.a, t1.b, x, y 
    FROM t1 JOIN (VALUES (1, 0.5), (2, -0.5)) AS weights (x, y) ON t1.a = x
