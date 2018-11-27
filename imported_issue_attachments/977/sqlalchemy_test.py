#!/usr/bin/env python
'''
Creates a test python db to play with
'''
import sys
import sqlalchemy as sa

def bind_meta(engine):
    return sa.MetaData(engine, True)

def get_db(url, args):
    return sa.create_engine(url, connect_args=args)

CON_URL = 'postgres://localhost:5432/'
CON_ARGS = {
    'user'      : 'test',
    'password'  : 'test',
    'database'  : 'test',
}

db      = get_db(CON_URL, CON_ARGS)
meta    = bind_meta(db)

meta.drop_all()
meta    = bind_meta(db)

test_table = sa.Table('test_float', meta,
    # A table contains design id and blocks
     sa.Column('id', sa.Integer, primary_key=True),
     sa.Column('float_val', sa.Float())
)

meta.create_all()
test_table.insert().execute([
    {'float_val': float('inf')},    
    {'float_val': float('-inf')},    
    {'float_val': float('nan')},    
    {'float_val': float('InfinItY')},    
    {'float_val': float('-InFiNity')},    
    {'float_val': float('NaN')},    
    {'float_val': 'InfinItY'},    
    {'float_val': '-InFiNity'},    
    {'float_val': 'NaN'},    
])
