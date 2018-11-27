from sqlalchemy.sql import ClauseVisitor, _is_literal, ClauseList

'''
 IMO the checks should be only defensive, i.e.
 disable only impossibly-wrong stuff, and pass all else - be decided by sql-server.
e.g. if some dialect/server may accept   t.col1 IN (t.col2, t.col3+abc), let it be.

Still, this below is trying to mime the current checks
'''

####### start patch
import vis4check
_Visitor4check_in_ = vis4check.makeClauseVisitor4check(
        allowed= [  ClauseVisitor.visit_bindparam,
                    ClauseVisitor.visit_binary,
                    # more? less?
                ] )
_visitor4check_in_ = _Visitor4check_in_()

def in_(self, *other):
    if len(other) == 0:
        return self.__eq__(None)
    elif len(other) == 1:
        if hasattr(other[0], '_selectable'):
            return self._compare('IN', other[0], negate='NOT IN')   #single selectable
            #XXX hmmm, columns and comparisons HAVE ._selectable too, is this ok?
            #e.g. t.col1 in t.col2  ;  t.col in (a < b)
        else:
            return self.__eq__( other[0])    #single item -> ==

    args = []
    try:
        for o in other:
            if not _is_literal(o):
                o.accept_visitor( _visitor4check_in_)
            else:
                o = self._bind_param(o)
            args.append(o)
    except _visitor4check_in_.RejectedNode:
        raise exceptions.InvalidRequestError( "in() function accepts only multiple literal values, or a single selectable as an argument")
    return self._compare('IN', ClauseList(parens=True, *args), negate='NOT IN')

############### eo patch
#apply it
from sqlalchemy import sql
sql._CompareMixin.in_ = in_

################
#now the test
from sqlalchemy import *

t = table('table', column('col1'))

for name, args, expected in [
        #i'm not sure - can this be used for integers ? probably yes,
        # as it becomes just (x==a or x==b or x==c ... )
#plain str
    ('col in (a )',           ['a']                       , None ),
    ('col in (a, b)',         ['a','b']                   , None ),
#literals - single
    ('col in (lit)',          [ literal('a') ]            , None ),
    ('col in (lit, b)',       [ literal('a'), 'b']        , None ),
    ('col in (lit, lit)',     [ literal('a'), literal('b') ], None ),
    ('col in (a, lit)',       [ 'a', literal('b') ]       , None ),
#expressions of consts/literals
    ('col in (lit+a)',        [ literal('a') +'a' ]       , None ),
    ('col in (lit+a, b)',     [ literal('a') +'a', 'b' ]  , None ),
    ('col in (lit+lit,lit)',  [ literal('a') +literal('a'), literal('b') ], None ),
    ('col in (a, lit+b)',     [ 'a', literal('b') +'b' ]  , None ),
#booleanExpr - XXX - is this accepted or they should be rejected too?
    ('col in (a > lit)',      [ literal('a') < 'b' ]      , None ),
#single col -> == ??????????
    ('col in (col)',          [ t.c.col1  ],                None ),
#these should NOT pass - non const/non-literals
    ('col in (a, col)',       [ 'a',          t.c.col1     ], exceptions.InvalidRequestError ),
    ('col in (lit, col)',     [ literal('a'), t.c.col1     ], exceptions.InvalidRequestError ),
    ('col in (lit, col+a',    [ literal('a'), t.c.col1+'a' ], exceptions.InvalidRequestError ),
#    ('col in (lit, a+col)',   [ literal('a'), 'a'+t.c.col1 ], exceptions.InvalidRequestError ), #ticket 474
]:
    try:
        result = str( t.c.col1.in_( *args))       #this result is _very_ diferent from expected...
    except expected, e:
        result = expected
    except Exception, e:
        result = e.__class__.__name__+':'+str(e)
        import traceback; traceback.print_exc()


    if result != expected:
        print '%-20s !!!!' % name, result #, '!=', expected
    else:
        print '%-20s >>>>' % name, result

    #assert result == expected

output_if_patched = '''
col in (a )          !!!! "table".col1 = :table_col1
col in (a, b)        !!!! "table".col1 IN (:table_col1, :table_co_1)
col in (lit)         !!!! "table".col1 = :literal
col in (lit, b)      !!!! "table".col1 IN (:literal, :table_col1)
col in (lit, lit)    !!!! "table".col1 IN (:literal, :liter_1)
col in (a, lit)      !!!! "table".col1 IN (:table_col1, :literal)
col in (lit+a)       !!!! "table".col1 IN (:literal + :liter_1)
col in (lit+a, b)    !!!! "table".col1 IN (:literal + :liter_1, :table_col1)
col in (lit+lit,lit) !!!! "table".col1 IN (:literal + :liter_1, :liter_2)
col in (a, lit+b)    !!!! "table".col1 IN (:table_col1, :literal + :liter_1)
col in (a > lit)     !!!! "table".col1 IN (:literal < :liter_1)
col in (col)         !!!! "table".col1 IN "table".col1
col in (a, col)      >>>> sqlalchemy.exceptions.InvalidRequestError
col in (lit, col)    >>>> sqlalchemy.exceptions.InvalidRequestError
col in (lit, col+a   >>>> sqlalchemy.exceptions.InvalidRequestError
'''

output_if_not_patched_at_all = '''
col in (a )          !!!! "table".col1 = :table_col1
col in (a, b)        !!!! "table".col1 IN (:table_col1, :table_co_1)
col in (lit)         !!!! "table".col1 = :literal
col in (lit, b)      !!!! AttributeError:'module' object has no attribute 'InvalidRequestException'
col in (lit, lit)    !!!! AttributeError:'module' object has no attribute 'InvalidRequestException'
col in (a, lit)      !!!! "table".col1 IN (:table_col1, :table_co_1)
col in (lit+a)       !!!! "table".col1 IN (:literal + :liter_1)
col in (lit+a, b)    !!!! AttributeError:'module' object has no attribute 'InvalidRequestException'
col in (lit+lit,lit) !!!! AttributeError:'module' object has no attribute 'InvalidRequestException'
col in (a, lit+b)    !!!! "table".col1 IN (:table_col1, :table_co_1)
col in (a > lit)     !!!! "table".col1 IN (:literal < :liter_1)
col in (col)         !!!! "table".col1 IN "table".col1
col in (a, col)      !!!! "table".col1 IN (:table_col1, :table_co_1)
col in (lit, col)    !!!! AttributeError:'module' object has no attribute 'InvalidRequestException'
col in (lit, col+a   !!!! AttributeError:'module' object has no attribute 'InvalidRequestException'
'''

output_if_not_patched_but_InvalidRequestException_fixed = '''
col in (a )          !!!! "table".col1 = :table_col1
col in (a, b)        !!!! "table".col1 IN (:table_col1, :table_co_1)
col in (lit)         !!!! "table".col1 = :literal
col in (lit, b)      !!!! InvalidRequestError:in() function accepts only multiple literal values, or a single selectable as an argument
col in (lit, lit)    !!!! InvalidRequestError:in() function accepts only multiple literal values, or a single selectable as an argument
col in (a, lit)      !!!! "table".col1 IN (:table_col1, :table_co_1)
col in (lit+a)       !!!! "table".col1 IN (:literal + :liter_1)
col in (lit+a, b)    !!!! InvalidRequestError:in() function accepts only multiple literal values, or a single selectable as an argument
col in (lit+lit,lit) !!!! InvalidRequestError:in() function accepts only multiple literal values, or a single selectable as an argument
col in (a, lit+b)    !!!! "table".col1 IN (:table_col1, :table_co_1)
col in (a > lit)     !!!! "table".col1 IN (:literal < :liter_1)
col in (col)         !!!! "table".col1 IN "table".col1
col in (a, col)      !!!! "table".col1 IN (:table_col1, :table_co_1)
col in (lit, col)    >>>> sqlalchemy.exceptions.InvalidRequestError
col in (lit, col+a   >>>> sqlalchemy.exceptions.InvalidRequestError
'''

