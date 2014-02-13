## PGValues

This recipe produces a Postgresql `VALUES` construct.


    #!html
    
    <div style="margin:5px 5px 20px 5px;padding:10px;border:1px dotted;background:#FFEEEE">
    <h1 style="color: red;margin:0;padding:0">Warning</h1>
    
    The <code>compiler.render_literal_value()</code> method call illustrated below performs only rudimentary quoting and is <span style="color:red;font-weight:bold">not secure</span> for unsanitized input.  Only use this recipe with internally generated application values.
    </div>



    #!python
    from sqlalchemy import *
    from sqlalchemy.ext.compiler import compiles
    from sqlalchemy.sql.expression import FromClause
    from sqlalchemy.sql import table, column
    
    class values(FromClause):
        def __init__(self, *args):
            self.list = args
    
        def _populate_column_collection(self):
            self._columns.update(
                [% i, column("column%d" % i))
                        for i in xrange(1, len(self.list[0](("column%d")) + 1)]
            )
    
    @compiles(values)
    def compile_values(element, compiler, asfrom=False, **kw):
        v = "VALUES %s" % ", ".join(
            "(%s)" % ", ".join(compiler.render_literal_value(elem, None) for elem in tup)
            for tup in element.list
        )
        if asfrom:
            v = "(%s)" % v
        return v
    
    if __name__ == '__main__':
        t1 = table('t1', column('a'), column('b'))
        t2 = values((1, 0.5), (2, -0.5)).alias('weights')
        print select([t2](t1,)).select_from(t1.join(t2, t1.c.a==t2.c.column2))


renders:


    SELECT t1.a, t1.b, weights.column1, weights.column2 
    FROM t1 JOIN (VALUES (1, 0.5), (2, -0.5)) AS weights ON t1.a = weights.column2
