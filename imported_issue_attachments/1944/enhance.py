from sqlalchemy.sql import ColumnElement,ClauseElement,Select,FromClause,Alias
from sqlalchemy.sql.expression import Update
from sqlalchemy.ext import compiler
from sqlalchemy import exc

from sqlalchemy import Column,Table

def recurseClauseElement(ce,f):
    if not f(ce): return
    for c in ce.get_children():
        if isinstance(c,ClauseElement):
            recurseClauseElement(c,f)

def _find_src_selectables(update_stmt):
    tables=set()
    # search for tables in the values part of UPDATE
    # skip over SELECT objects

    def findtables(ce):
        if isinstance(ce,Select):
            # don't recurse into select (it's already implicitly correlated by MySQL)
            return False
        elif isinstance(ce,Column):
            if ce.table is not update_stmt.table:
                tables.add(ce.table)
            return False # done
        elif isinstance(ce,Table) and ce is not update_stmt.table:
            tables.add(ce)
            return False # done
        return True

        
    def findselects(ce):
        if isinstance(ce,FromClause) and ce is not update_stmt.table:# pickup aliases
             if not isinstance(ce,Table) and not isinstance(ce,Alias):
                raise exc.CompileError("selectable (%s) must have an alias: try using the alias() method" % ce)
             tables.add(ce)
             return False # done
        elif isinstance(ce,Column):
            return findselects(ce.table)# work up
        return True

    for v in update_stmt.parameters.itervalues():
        if isinstance(v,ClauseElement):
             recurseClauseElement(v,findtables)

    if update_stmt._whereclause is not None:
        recurseClauseElement(update_stmt._whereclause,findselects)

    return tables

@compiler.compiles(Update,'mysql')
def check_extra_tables(update_stmt,compiler,**kw):
    selectables=_find_src_selectables(update_stmt)
    if not selectables:
        return compiler.visit_update(update_stmt,**kw)
    
    target=[compiler.process(s,asfrom=True) for s in selectables]

    p=compiler.preparer
    def ft(tbl):
        if tbl is not update_stmt.table:  
            # wait to format update.table
            return save_ft(tbl)
        # reset method
        p.format_table = save_ft
        # return a comma separated list of tables and selects
        return save_ft(update_stmt.table) + ',' + (','.join(target))

    # swap in our table renderer
    save_ft=p.format_table
    p.format_table = ft
    try:
        return compiler.visit_update(update_stmt,**kw)
    finally:
        # in case of exception
        if p.format_table is not save_ft:
            p.format_table = save_ft

from sqlalchemy import *
def test():
    metadata=MetaData()
    metadata.bind='mysql://user:password@localhost/test'
    #metadata.bind='sqlite:///test.sqlite'
    main=Table('main',metadata,
        Column('locus',String(11),primary_key=True),
        Column('description',Text))
    desc=Table('description',metadata,
        Column('locus',None,ForeignKey(main.c.locus),primary_key=True),
        Column('simple',Text),
        Column('complex',Text))
    pub=Table('publications',metadata,
        Column('locus',None,ForeignKey(main.c.locus)),
        Column('pubid',Integer),
        UniqueConstraint('locus','pubid')
        )

    metadata.drop_all(checkfirst=True)
    metadata.create_all()
    loci=['At1G50200.1','At1G52010.1']
    main.insert().execute([dict(locus=l) for l in loci])
    desc.insert().execute([dict(locus=l,simple='protein',complex='something about'+l) for l in loci])
    pub.insert().execute([dict(locus=l,pubid=id) for l in loci for id in range(5)])
    # setup done
    def st():
        for row in select([main]).execute():
            print row
    q=main.update().values({main.c.description:select([desc.c.complex]).where(desc.c.locus==main.c.locus).as_scalar()})
    print q
    q.execute()
    st()
    print 'ok worked before'

    main_desc=desc.c.simple+':'+ desc.c.complex
    # this now works
    q=main.update(main.c.locus==desc.c.locus,values={main.c.description:main_desc})
    print q
    q.execute()
    st()
    print 'ok works now'
    s=select([pub.c.locus,func.count(pub.c.pubid).label('num')]).group_by(pub.c.locus)
    s=s.alias()

    q=main.update().where(main.c.locus==s.c.locus).values({main.c.description:s.c.num})
    print q
    q.execute()
    st()
    print 'ok works now'
if __name__=='__main__':
    test()
