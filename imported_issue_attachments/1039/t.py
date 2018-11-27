from sqlalchemy import *
from sqlalchemy.orm import *

engine = create_engine('sqlite:///:memory:')
metadata = MetaData()
metadata.bind = engine

base = Table('base', metadata,
    Column('id', Integer, primary_key = True),
    Column('type', String(40)))

child = Table('child', metadata,
    Column('base_id', Integer, ForeignKey(base.c.id), primary_key = True),
    Column('title', String(64)),
    Column('parent_id', Integer, ForeignKey('child.base_id'))
)

class Base(object):
    pass

class Child(Base):
    pass

def base_mapper(class_, table, inherit_condition, properties=None):
    return mapper(
            class_,
            table,
            inherits=Base,
            polymorphic_identity=table.name,
            inherit_condition=inherit_condition,
            properties=properties
        )

for i in [base.c.id==child.c.base_id, child.c.base_id==base.c.id]:

    metadata.drop_all()
    metadata.create_all()

    clear_mappers()

    mapper(Base, base, polymorphic_on=base.c.type, polymorphic_identity='base')
    base_mapper(Child, child, i, {})

    session = create_session(bind=engine)

    c1=Child()
    c1.title='1'
    session.save(c1)
    session.flush()
    assert c1.id == 1

    c2=Child()
    c2.title='2'
    session.save(c2)
    session.flush()
    assert c2.id == 2

    del c1
    del c2
    session.clear()

    c1 = session.query(Base).get(1)
    c2 = session.query(Base).get(2)
    assert c2.title == '2', 'PASS WITH CONDITION "%s" FAILED' % i

    print 'PASS WITH CONDITION "%s" FINISHED' % str(i)
