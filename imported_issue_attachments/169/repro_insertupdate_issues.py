import time
from sqlalchemy import *
#import wingdbstub
def run(e):
    CURRENT_TIMESTAMP=func.current_timestamp
    #CURRENT_TIMESTAMP=func.now
    TIME=list(time.localtime())
    times=[tuple([TIME[0] - i] + TIME[1:]) for i in range(8)]
    
    for t in [
        Table('t1',e,
              Column('id', Integer, nullable=False,primary_key=True),
              Column('changed', DATETIME, nullable=False,
                     default=PassiveDefault(CURRENT_TIMESTAMP())
                     ),
              Column('name', String, nullable=False,default='anon')),
        Table('t2',e,
                Column('id', Integer, nullable=False,primary_key=True),
                Column('changed', DATETIME, nullable=False,
                    default=ColumnDefault(time.strftime('%Y-%m-%d %H:%M:%S', times[1]))
                    ),
                Column('name', String, nullable=False,default='anon'))]:
        try:
            t.create()
        except SQLError:
            t.drop()
            t.create()
        try:
            # doc/sqlconstruction.html#constructing_bindparams_precompiling
            '''By throwing the compile() method onto the end of any query
            object, the query can be "compiled" by the SQLEngine into a
            sqlalchemy.sql.Compiled object just once, and the resulting
            compiled object reused, which eliminates repeated internal
            compilation of the SQL string'''
            
            Ir1=t.insert().compile(e, dict(changed=CURRENT_TIMESTAMP()))
            Ir2=t.insert().compile(e, dict(changed=CURRENT_TIMESTAMP()))
            Ir3=t.insert(values=dict(changed=CURRENT_TIMESTAMP()))
            Ir4=t.insert(values=dict(changed=CURRENT_TIMESTAMP()))
            Ir5=t.insert(values=dict(changed=time.strftime('%Y-%m-%d %H:%M:%S', times[1])))
            
            Ir1.execute(name='bill')
            Ir2.execute(name='ben')
            Ir3.execute(name='bob')
            Ir4.execute(name='tom',changed=time.strftime('%Y-%m-%d %H:%M:%S', times[1]))
            Ir5.execute(name='dick',changed=time.strftime('%Y-%m-%d %H:%M:%S', times[1]))
            Ir4.execute(name='harry',changed=CURRENT_TIMESTAMP())
            Ir5.execute(name='sue',changed=CURRENT_TIMESTAMP())
            
            for r in t.select().execute():
                print "Got:%s" % str(r)
            print ("Expecting DATETIME populated with result from compiled in " +
               "CURRENT_TIMESTAMP() rather than None")
            print "Expecting tom & dick to be 2005, and harry & sue to be current datetime"
            print
            
            #NOTE:precompiled updates don't work
            Ur1=t.update(t.c.name=='bill').compile(e, dict(changed=CURRENT_TIMESTAMP()))
            Ur2=t.update(t.c.name=='ben').compile(e, dict(changed=CURRENT_TIMESTAMP()))
            Ur3=t.update(t.c.name=='bob', values=dict(changed=CURRENT_TIMESTAMP()))
            Ur4=t.update(t.c.name=='tom', values=dict(changed=CURRENT_TIMESTAMP()))
            Ur5=t.update(t.c.name=='dick',values=dict(changed=time.strftime('%Y-%m-%d %H:%M:%S', times[2])))
            Ur6=t.update(t.c.name=='harry', values=dict(changed=CURRENT_TIMESTAMP()))
            Ur7=t.update(t.c.name=='sue',values=dict(changed=time.strftime('%Y-%m-%d %H:%M:%S', times[2])))

            Ur1.execute(name='bill2')
            Ur2.execute(name='ben2')
            Ur3.execute(name='bob2')
            Ur4.execute(name='tom2',changed=time.strftime('%Y-%m-%d %H:%M:%S', times[3]))
            Ur5.execute(name='dick2',changed=time.strftime('%Y-%m-%d %H:%M:%S', times[3]))
            Ur6.execute(name='harry2',changed=CURRENT_TIMESTAMP())
            Ur7.execute(name='sue2',changed=CURRENT_TIMESTAMP())

            for r in t.select().execute():
                print "Got:%s" % str(r)
            print ("Expecting DATETIME populated with result from compiled in " +
               "CURRENT_TIMESTAMP() rather than None")
            print "Expecting all names to be postfixed with '2', **NOTE** precompiled updates don't work."
            print "Expecting tom2,dick2 to be 2003 and harry2,sue2 to be current"
            print
            
        finally:
            try:
                t.drop()
            except SQLError:
                pass
            
if __name__=='__main__':
    e=create_engine('sqlite://')
    run(e)
    e=create_engine('mysql',
        dict(db='test',user='guest', passwd='guest',
            host='127.0.0.1',use_unicode='latin_1'),
        convert_unicode=True,
        encoding='latin1')
    run(e)
