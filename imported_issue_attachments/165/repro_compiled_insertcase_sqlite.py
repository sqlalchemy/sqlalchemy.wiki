from sqlalchemy import *
from sqlalchemy.ext.proxy import ProxyEngine
import wingdbstub
def run(*args, **kw):
    e=ProxyEngine()
    e.connect(*args, **kw)
    t1=Table('t1',e,
        Column('id', Integer, nullable=False,primary_key=True),
        Column('name', String, nullable=False,default='anon'),
        Column('familyname', String, nullable=False,default='anon'),
        Column('registered', DateTime,nullable=False,default='0000-00-00 00:00:00')
        )
    t1.create()
    insert=t1.insert().compile(e, dict(familyname='simpson', registered=func.current_timestamp()))
    insert.execute(name='bart')
    result=t1.select().execute()
    for r in result:
        print r
    
if __name__=='__main__':
    run('sqlite://:memory:',
        convert_unicode=True,
        encoding='latin1')
