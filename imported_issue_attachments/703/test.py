from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.ext.sessioncontext import SessionContext
from sqlalchemy.ext.assignmapper import assign_mapper

ctx = SessionContext(create_session)


m = MetaData('mssql://./test')

seq = Table('seq', m, 
        Column('seq', String(50), primary_key=True), 
        Column('nextval', Integer))
class Seq(object):
    pass
assign_mapper(ctx, Seq, seq)


def newid():
    s = Seq.query.filter_by(seq='tbl').one()
    s.nextval += 1
    return hex(s.nextval)

tbl = Table('tbl', m, 
        Column('id', String(50), primary_key=True, default=newid),
        Column('val', String))
class Tbl(object):
    pass
assign_mapper(ctx, Tbl, tbl)

seq.create()
tbl.create()

try:
    s = Seq()
    s.seq = 'tbl'
    s.nextval = 1
    ctx.current.flush()

    # When the default value for tbl.id is filled-in, this increments the sequence
    # The flush should mean that it's stored in the database
    t = Tbl()
    t.val = 'test'
    ctx.current.flush()
    
    assert Seq.query.filter_by(seq='tbl').one().nextval == 2 

    # Clear the session so we load the value from the database    
    # This should return 2, however, the assert fails, as the previous increment 
    # wasn't written to the database
    ctx.current.clear()
    assert Seq.query.filter_by(seq='tbl').one().nextval == 2

finally:
    seq.drop()
    tbl.drop()
