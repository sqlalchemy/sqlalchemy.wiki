# coding: utf-8
# -*- fill-column: 78 -*-
"""
MySQL/Postgresql Extension to the UPDATE command (FIXME)
--------------------------------------------------------

SQLAlachemy now supports a wider range of UPDATE options for MySQL and Postgresql. For
example you can use the input from another table without creating a sub select::

  T.update().values({T.c.col:S.c.col}).where(T.c.id == S.c.id)

or use a select object directly::

  S1=select([S.c.id,(S.c.col1+S.c.col2).label('sum')]).alias()
  T.update(T.c.id==S1.c.id,values={T.c.col:S1.c.sum})
  
MySQL also permits you to update against a join object (inner or outer)
(join clauses currently have no update method)::

  update(join(T,S,S.id == T.id)).values({T.c.col:S.c.col1 + S.c.col2})
  
Note that if the table to be updated is much larger than the source table
then these methods are much more efficent than using a select such as::

  T.update().values({T.c.col:select([S.c.col]).where(S.c.id==T.c.id).as_scalar())
  
since this method updates *all* columns of the T table not just those with an active join.

TODO:
----- 
*   indeterminancy if (effective) joins don't match single rows.
*   find suitable T,S table names from SQL documentation
"""
from sqlalchemy.sql import ColumnElement,ClauseElement,Select,FromClause,Alias,Join
from sqlalchemy.sql.expression import Update
from sqlalchemy.ext import compiler
from sqlalchemy import exc

from sqlalchemy import Column,Table

def recurseClauseElement(ce,f,**opts):
    if not f(ce): return
    for c in ce.get_children(**opts):
        if isinstance(c,ClauseElement):
            recurseClauseElement(c,f,**opts)

def _find_src_selectables(update_stmt):
    selectables=set()
    # search for tables in the values part of UPDATE
    # skip over SELECT objects

    def findtables(ce):
        if isinstance(ce,Select):
            # don't recurse into select (it's already implicitly correlated by MySQL and Postgresql)
            return False # done
        elif isinstance(ce,Column):
            if ce.table is not update_stmt.table:
                selectables.add(ce.table)
            return False # done
        elif isinstance(ce,Table) and ce is not update_stmt.table:
            selectables.add(ce)
            return False # done
        return True

        
    def findselects(ce):
        if isinstance(ce,FromClause) and ce is not update_stmt.table:# pickup aliases
            if not isinstance(ce,Table) and not isinstance(ce,Alias):
                raise exc.CompileError("selectable (%s) must have an alias: try using the alias() method" % ce)
            selectables.add(ce)
            return False # done
        elif isinstance(ce,Column):
            return findselects(ce.table)# work up
        return True

    if update_stmt.parameters is not None:
        for v in update_stmt.parameters.itervalues():
            if isinstance(v,ClauseElement):
                 recurseClauseElement(v,findtables)

    if update_stmt._whereclause is not None:
        recurseClauseElement(update_stmt._whereclause,findselects)

    if not isinstance(update_stmt.table,Table):
        # Join Clause
        st=set()
        def findtables(ce):
            if isinstance(ce,Column):
                st.add(ce.table)
                return False
            elif isinstance(ce,Table):
                st.add(ce)
                return False
            return True
        recurseClauseElement(update_stmt.table,findtables)
        # don't want multiple joins
        selectables = selectables - st

    return selectables

@compiler.compiles(Update,'mysql')
def update_mysql(update_stmt,compiler,**kw):
    
      
    def visit_update(self, update_stmt):
        selectables=[update_stmt.table]+list(_find_src_selectables(update_stmt))
        self.stack.append({'from': set(selectables)})
        self.isupdate = True
        target=[self.process(t,asfrom=True) for t in selectables]
        colparams = self._get_colparams(update_stmt)

        text = "UPDATE " + ','.join(target) + \
                " SET " + ', '.join(["%s=%s" % (self.preparer.format_column(c[0]), c[1]) for c in colparams])

        if update_stmt._whereclause is not None:
            text += " WHERE " + self.process(update_stmt._whereclause)

        limit = update_stmt.kwargs.get('mysql_limit', None)
        if limit:
            text += " LIMIT %s" % limit

        self.stack.pop(-1)

        return text
        
    return visit_update(compiler,update_stmt)

@compiler.compiles(Update,'postgresql')
def update_postgresql(update_stmt,compiler,**kw):
        
    def visit_update(self, update_stmt):
        selectables=list(_find_src_selectables(update_stmt))
        self.stack.append({'from': set([update_stmt.table]+selectables)})

        self.isupdate = True
        colparams = self._get_colparams(update_stmt)

        text = "UPDATE " + self.preparer.format_table(update_stmt.table)
        
        text += ' SET ' + \
                ', '.join(
                        self.preparer.quote(c[0].name, c[0].quote) + '=' + c[1]
                      for c in colparams
                )

        if selectables:
            text += ' FROM '+ ','.join(self.process(t,asfrom=True) for t in selectables)

        if update_stmt._returning:
            self.returning = update_stmt._returning
            if self.returning_precedes_values:
                text += " " + self.returning_clause(update_stmt, update_stmt._returning)
                
        if update_stmt._whereclause is not None:
            text += " WHERE " + self.process(update_stmt._whereclause)

        if self.returning and not self.returning_precedes_values:
            text += " " + self.returning_clause(update_stmt, update_stmt._returning)
            
        self.stack.pop(-1)

        return text

    return visit_update(compiler,update_stmt)

from sqlalchemy import *
#from sqlalchemy import sql, exc, schema, types as sqltypes
#from sqlalchemy.dialects.mysql import base as mysql
from sqlalchemy.test.testing import eq_
from sqlalchemy.test import testing,TestBase,AssertsExecutionResults,AssertsCompiledSQL
#from sqlalchemy.test.engines import utf8_engine
class UpdateMixIn(object):
    @classmethod  
    def teardown_class(cls):
        metadata.drop_all()
    @classmethod
    def setup_class(cls):
        global metadata,target,desc,pub
        metadata = MetaData(testing.db)

        target=Table('target',metadata,
            Column('locus',String(11),primary_key=True),
            Column('description',Text),
            Column('num',Integer,default=-1))

        desc=Table('description',metadata,
            Column('locus',String(11),ForeignKey(target.c.locus),
                primary_key=True),
            Column('summary',Text),
            Column('verbose',Text),
            Column('count1',Integer),
            Column('count2',Integer)
            )
        pub=Table('publications',metadata,
            Column('locus',String(11),ForeignKey(target.c.locus)),
            Column('pubid',Integer),
            UniqueConstraint('locus','pubid')
            )
        metadata.drop_all(checkfirst=True)
        metadata.create_all()
        cls._load_tabledata()
    # #rows in our test tables
    LARGE=20
    SMALL=2
    NPUBS=5
    loci=['At1G%3.3d00.1' % n for n in range(LARGE)]
    
    @classmethod   
    def _load_tabledata(cls):
        from random import randint
        r=lambda:randint(0,100000)
        summary=['protein','tRNA','mRNA','cDNA'] 

        target.insert().execute([dict(locus=l) for l in cls.loci])        

        desc.insert().execute([dict(locus=l,summary=summary[idx % len(summary)]
            ,verbose=l+' has %d'  % r(),count1=r(),count2=r()) 
                        for idx,l in enumerate(cls.loci[:cls.SMALL])])
        # try groups
        pub.insert().execute([dict(locus=l,pubid=id) 
                        for l in cls.loci[:cls.SMALL] for id in range(cls.NPUBS)])

    @classmethod
    def _reload_target(cls):
        target.update().values({target.c.num:-1,target.c.description:None}).execute();
    @classmethod    
    def _check(cls,rowassert,test_msg):
        q=select([target]+[col for col in desc.c if not col.primary_key])
        q=q.select_from(outerjoin(target,desc))
        for row in q.execute():
            rowassert(row,test_msg)
            
    def create_update_join(self):
        '''viz: UPDATE (T JOIN S WHERE T.id = S.id) SET T.col=S.col '''
        s=select([desc.c.locus,(desc.c.summary+':'+desc.c.verbose).label('d2'),
                 (desc.c.count1+desc.c.count2).label('sum')])
        s=s.alias('myalias')# must be alias for MySQL otherwise you get 
                            # 'Every derived tablemust have its own alias' error
        join_obj=join(target,s,target.c.locus==s.c.locus)
        q=update(join_obj,values={target.c.description:s.c.d2,target.c.num:s.c.sum})
        return q
    def create_update_w_select2(self):
        '''viz: UPDATE T,Selectable SET T.col = Selectable.col WHERE T.id = Selectable.id'''
        s1=select([pub.c.locus,func.count(pub.c.pubid).label('num2')]).group_by(pub.c.locus)
        s=s1.alias('myalias')
        q= target.update().where(target.c.locus==s.c.locus).values({target.c.num:s.c.num2}) 
        return q,s1 # hack,hack

    def create_w_select(self):
        '''viz: UPDATE T SET T.col=(SELECT G.col FROM G where G.id = T.id) '''
        return target.update().values({
        target.c.description:select([desc.c.summary+':'+desc.c.verbose]).where(
            desc.c.locus==target.c.locus).limit(1).as_scalar(),
        target.c.num:        select([desc.c.count1+desc.c.count2]).where(
            desc.c.locus==target.c.locus).limit(1).as_scalar()
        })
    def create_w_implicit(self):
        '''viz: UPDATE T1,T2 SET T1.col=T2.col WHERE T1.id = T2.id'''
        target_desc=desc.c.summary+':'+ desc.c.verbose
        num=desc.c.count1+desc.c.count2
        return target.update(target.c.locus==desc.c.locus,
            values={target.c.description:target_desc,target.c.num:num})
    
    def test_update_w_select(self):

        def update_w_select():
            q=self.create_w_select()
            proxy=q.execute()
            @testing.fails_on('postgresql+zxjdbc','rowcount not returned')
            @testing.fails_on('mysql+zxjdbc','rowcount not returned')
            def checkrows():
                self.assert_(proxy.rowcount==self.LARGE,
                "UPDATE using SELECT should (but doesn't) touch all rows in table")
            checkrows()
            self._check(myassert,"UPDATE with correlated SELECT") 

        def myassert(row,test_msg):
            #print row
            # 
            self.assert_( row.description is None or row.description == row.summary+':'+row.verbose,
                test_msg+": update of description column failed")
            self.assert_( row.num is None or row.num == row.count1+row.count2
                ,test_msg+": update of num comlumn failed")

        try:
            self._reload_target()            
            update_w_select()
        finally:
            #meta.drop_all()
            pass
    def test_update_implicit(self):    
        ''' UPDATE T SET T.col = G.col1+G.col2 WHERE T.id = G.id '''
        def update_w_implicit():
            q= self.create_w_implicit()
            proxy=q.execute()
            @testing.fails_on('postgresql+zxjdbc','rowcount not returned')            
            @testing.fails_on('mysql+zxjdbc','rowcount not returned')
            def checkrows():
                self.assert_(proxy.rowcount==self.SMALL,
                    "UPDATE using SELECT should touch only joined rows")
            checkrows()
            self._check(myassert,"MySQL implicit join in UPDATE")                
        def myassert(row,test_msg):
            self.assert_( row.description is None or row.description == row.summary+':'+row.verbose,
                test_msg+": update of description column failed")
            self.assert_( row.num==-1 or row.num == row.count1+row.count2,
                test_msg+": update of num comlumn failed")
        try:
            self._reload_target()            
            update_w_implicit()
        finally:
            #meta.drop_all()
            pass
    def test_update_w_select2(self):
        def update_w_select2():
            # slow query for each row
            def num2(locus):
                q=s1.where(pub.c.locus==locus)
                proxy=q.execute()
                row= proxy.first()
                return row.num2 if row else None

            def myassert(row,msg):
                num=num2(row.locus)
                self.assert_((row.num == num and num == self.NPUBS) or (num is None and row.num ==  -1),msg)
            q,s1=self.create_update_w_select2()
            proxy=q.execute()
            @testing.fails_on('postgresql+zxjdbc','rowcount not returned')
            @testing.fails_on('mysql+zxjdbc','rowcount not returned')
            def checkrows():
                self.assert_(proxy.rowcount==self.SMALL,"UPDATE using SELECT should touch only joined rows")
            checkrows()
            self._check(myassert,"UPDATE with SELECT")   
        try:
            self._reload_target()            
            update_w_select2()
        finally:
            #meta.drop_all()
            pass  
class PsgUpdateTest(UpdateMixIn,TestBase,AssertsCompiledSQL):
    "Test postgresql update command"

    __only_on__ = 'postgresql' 
    def test_update_w_implicit_compile(self):
        format = '%(summary_1)s' if testing.db.dialect.paramstyle == 'pyformat' else  '?'
        print testing.db.dialect.paramstyle
        self.assert_compile(self.create_w_implicit(),(
         'UPDATE target SET description=(description.summary || %(summary_1)s || description."verbose")'
         ', num=(description.count1 + description.count2)'
         ' FROM description WHERE target.locus = description.locus'
         ).replace('%(summary_1)s',format));
        
class MyUpdateTest(UpdateMixIn,TestBase,AssertsCompiledSQL):
    "Test MySQL update command"

    __only_on__ = 'mysql'
    
    def test_update_join_compile(self): 
        format = testing.db.dialect.paramstyle == 'format' and '%s' or '?'
        self.assert_compile(self.create_update_join(),(
        'UPDATE target INNER JOIN'
        ' (SELECT description.locus AS locus, concat(concat(description.summary, %s), description.verbose) AS d2'
        ', description.count1 + description.count2 AS sum FROM description) AS myalias'
        ' ON target.locus = myalias.locus SET description=myalias.d2, num=myalias.sum').replace('%s',format))    

    def test_update_w_select2_compile(self):
        format = testing.db.dialect.paramstyle == 'format' and '%s' or '?'
        self.assert_compile(self.create_update_w_select2()[0],(
        'UPDATE target,(SELECT publications.locus AS locus, count(publications.pubid) AS num2'
        ' FROM publications GROUP BY publications.locus) AS myalias'
        ' SET num=myalias.num2 WHERE target.locus = myalias.locus').replace('%s',format))
    def test_update_w_implicit_compile(self): 
        format = testing.db.dialect.paramstyle == 'format' and '%s' or '?'
        self.assert_compile(self.create_w_implicit(),(
        'UPDATE target,description SET description=(concat(concat(description.summary, %s), description.verbose))'
        ', num=(description.count1 + description.count2) WHERE target.locus = description.locus'
        ).replace('%s',format));

    def test_update_join(self):
        def update_w_join():
            q=self.create_update_join()
            proxy=q.execute()
            @testing.fails_on('mysql+zxjdbc','rowcount not returned')
            def checkrows():
                self.assert_(proxy.rowcount==self.SMALL,"UPDATE using JOIN should touch joined rows")
            checkrows()
            self._check(myassert,"MySQL explicit join in UPDATE")   
            
        def myassert(row,test_msg):
            # description and num is untouched or updated
            self.assert_( row.description is None or row.description == row.summary+':'+row.verbose,
                test_msg+": update of description column failed")
            self.assert_( row.num==-1 or row.num == row.count1+row.count2,
                test_msg+": update of num comlumn failed")
        try:
            self._reload_target()            
            update_w_join()
        finally:
            #meta.drop_all()
            pass

       
