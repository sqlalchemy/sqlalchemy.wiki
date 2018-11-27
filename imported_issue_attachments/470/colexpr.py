#$Id: colexpr.py 973 2007-02-12 20:38:04Z sdobrev $

from sqlalchemy import *

column  = Column( 'column',  String)    #what if Integer??
column1 = Column( 'column1', String)

string = 's'
litera = literal('l')
integer= 213

def typname( t):
    try:
        return t.name
    except AttributeError:
        return type(t).__name__

ERR = 'ErroR'

def args2err( args):
    expect_err = False
    r = []
    for a in args:
        if a is ERR: expect_err = True      #dont compare clauseexpr!!
        else: r.append( a)
    return r, expect_err

#################
print '============================ operators associativity'

alltypes = [
#    [ integer], [ string], [ litera], [ column],

    [ string, string ],
    [ string, litera ],
    [ string, column ],
    [ string, integer   , ERR ],

    [ litera, string ],
    [ litera, column ],
    [ litera, litera ],
    [ litera, integer],

    [ column, string ],
    [ column, litera ],
    [ column, column ],
    [ column, integer],

    [ integer, string   , ERR ],
    [ integer, litera ],
    [ integer, column ],
    [ integer, integer],
]

import operator
ops = {
    '+': operator.add, '-': operator.sub,
    '*': operator.mul, '/': operator.div,
}

def oper( op, *args):
    args, expect_err = args2err( args)
    title = (' '+op+' ').join( typname(t) for t in args)

    op = ops[op]
    e = None
    arg = args[0]
    for a in args[1:]:
        try:
            arg = op( arg, a)
        except Exception,e:
            break

    ok = bool( expect_err) == bool( e)
    print ok and 'ok: ' or 'err:',  title
    if not ok:
        print '  expect:', expect_err and 'error' or 'ok'
        print '  result:', e or 'no-err'

for op in ops:
    print '--- operator', op, 'associativity'
    for tt in alltypes:
        oper( op, *tt)



#################
print '======================== like,endswith,startswith methods'


def test1arg( func, *typs):
    if isinstance( func, str):
        funcname = 'column.'+func
        func = getattr( column1, func)
    else:
        funcname = func.__name__

    title = funcname+ '( '+' + '.join( typname(t) for t in typs) +' )'
    print title

    arg = typs[0]
    for a in typs[1:]:
        try:
            arg = arg + a
        except Exception,e:
            print '     err: adding', a, e
            break
    else:
        try:
            se = func( arg )
        except Exception,e:
            print '     err: calling', e

alltypes = [
    [ string ],
    [ litera ],
    [ column ],

    [ string, litera ],
    [ string, column ],

    [ litera, string ],
    [ litera, column ],
    [ litera, litera ],

    [ column, string ],
    [ column, litera ],
    [ column, column ],
]

funcs = 'endswith startswith like'.split()

for tt in alltypes:
    for f in funcs:
        test1arg( f, *tt)


#################
print '============================ column.in_'

inargs = [
    [ 123           , ERR ],     #???
    [ 'aa'],
    [ 'aa', 'bb' ],
    [ literal('aa') ],
    [ literal('aa'), 'bb' ],
    [ 'aa', literal('bb') ],
    [ literal('aa'), literal('bb') ],
    [ literal('aa') + 'bb', literal('cc') ],   #expr of literals+consts
    [ literal('aa') + literal('bb'), literal('cc') ],

    [ column, 'bb'                  , ERR ],   #non (const-or-literal) simple expression + const
    [ column, literal('bb')         , ERR ],   #non (const-or-literal) simple expression + literal
    [ column + 'aa', literal('bb')  , ERR ],   #non (const-or-literal) complex expression
]

for args in inargs:
    args, expect_err = args2err( args)
    e = None
    try:
        column1.in_( *args)
    except Exception,e:
        pass
    ok = bool( expect_err) == bool( e)
    print ok and 'ok ' or 'err', 'column.in_( ' +', '.join( str(a) for a in args) +' )'
    if not ok:
        print '  expect:', expect_err and 'error' or 'ok'
        print '  result:', e or 'no-err'

# vim:ts=4:sw=4:expandtab
