from sqlalchemy import create_engine
from sqlalchemy import Column, ForeignKey, MetaData, Table
from sqlalchemy import Integer
from sqlalchemy.orm import relation, mapper, sessionmaker

TABLES = []

metadata = MetaData()
Session = sessionmaker()

a_table = Table(
    'thirty_characters_table_xxxxxx',
    metadata,
    Column('id', Integer, primary_key=True)
)

other_table = Table(
    'other_thirty_characters_table_',
    metadata,
    Column('id', Integer, primary_key=True),
    Column('thirty_characters_table_id',
        Integer,
        ForeignKey('thirty_characters_table_xxxxxx.id'),
        primary_key=True
    )
)

class A(object):
    pass

class Other(object):
    pass

a_mapper = mapper(
    A,
    a_table
)

other_mapper = mapper(
    Other,
    other_table,
    properties={
        'as': relation(
            A,
            primaryjoin=other_table.c.thirty_characters_table_id==a_table.c.id,
            backref='others',
            lazy=False
        )
    }
)

def create():
    a_table.create(checkfirst=True)
    other_table.create(checkfirst=True)

def test():
    db = Session()

    q = db.query(Other)
    q.all()

def drop():
    other_table.drop(checkfirst=True)
    a_table.drop(checkfirst=True)

if __name__ == '__main__':
    engine = create_engine('oracle://scott:tiger@localhost:1521/ORCL')
    metadata.bind = engine
    Session.configure(bind=engine)
    
    create()

    test()

    drop()
