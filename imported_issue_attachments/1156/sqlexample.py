import processing, sys, random, time
from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy import select, delete
from sqlalchemy import Table, Column, Integer, Float, String, ForeignKey, DateTime, create_engine
from sqlalchemy.orm import relation, mapper, backref
from sqlalchemy import MetaData

metadata = MetaData()

rubbish_table = Table('rubbish', metadata, 
                      Column('id', Integer, primary_key=True),
                      Column('name', Integer),
                      )
                      
class Rubbish(object):
    def __init__(self, name):
        self.name = name
        
mapper(Rubbish, rubbish_table)


class RubbishFactory:
    def __init__(self, session):
        self.session = session
        
    def load_data(self, data):
        for i in range(0, len(data), 10):
            for item in data[i:i+10]:
                rubbish = Rubbish(name=item)
                self.session.save(rubbish)
            self.session.flush()
            
        
        
class RubbishProcess(processing.Process):
    def __init__(self, session, data):
        self.session = session
        self.data = data
        
        self.factory = RubbishFactory(self.session)
        processing.Process.__init__(self)
        
    def run(self):
        self.factory.load_data(self.data)
        self.session.commit()
        
if __name__ == '__main__':
    
    
    """data1 = [random.randint(0, 100) for i in range(10000)]
    data2 = [random.randint(0, 100) for i in range(10000)]
    p1 = RubbishProcess(data1)
    p2 = RubbishProcess(data2)
    p1.start()
    p2.start()"""
    

    engine = create_engine('postgres://cswank@localhost/sql_test')
    metadata = metadata
    metadata.bind = engine
    metadata.create_all()
    Session = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = Session()
    p = [RubbishProcess(session, [random.randint(0, 100) for i in range(10)]) for j in range(2)]
    [x.start() for x in p]
