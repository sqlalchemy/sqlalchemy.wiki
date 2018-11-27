from sqlalchemy.sql import ClauseVisitor

def makeClauseVisitor4check( allowed =(), notallowed =()):
    assert allowed or notallowed

    class ClauseVisitor4check( ClauseVisitor):
        class RejectedNode( Exception): pass
    def error( *a,**k): raise ClauseVisitor4check.RejectedNode

    for k in dir( ClauseVisitor):
        if not k.startswith( 'visit_'): continue
        v = getattr( ClauseVisitor, k)
        assert callable(v)
        if v in notallowed or v not in allowed:
            setattr( ClauseVisitor4check, k, error)

    return ClauseVisitor4check

if __name__ == '__main__':
    from sqlalchemy import *
    t = table('table', column('col1'))

    Vis = makeClauseVisitor4check( allowed= [ ClauseVisitor.visit_bindparam, ClauseVisitor.visit_binary ] )

    v = Vis()
    for e in [
        #ok
         literal(1),
         literal(2) + 1,
         #2 + literal(3) - 7,   #needs ticket 474
        #reject
         t.c.col1 + 1,
         literal(2) + t.c.col1 - 3,
         #2 + t.c.col1,         #needs ticket 474
         #2 + literal(3) - t.c.col1,    #needs ticket 474

         literal(2) > 3,    #XXX is this accept or reject???
         (literal(2) > 3) & (literal(1) > literal(0)),    #is this accept or reject???
    ]:
        try:
            e.accept_visitor( v)
        except Vis.RejectedNode:
            print 'REJECT', e
    #        import traceback; traceback.print_exc()
        else: print 'ACCEPT', e
