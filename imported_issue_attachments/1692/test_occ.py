
import uuid
import sqlalchemy as sql
from sqlalchemy import orm
from sqlalchemy.ext.declarative import declarative_base

__metaclass__ = type

engine = sql.create_engine('sqlite:///:memory:')
metadata = sql.MetaData(bind=engine)
DB = orm.sessionmaker(bind=engine, autocommit=False)
T = declarative_base(metadata=metadata)

class P(T):
    __tablename__ = 'p'
    id = sql.Column(sql.String, primary_key=True)
    version = sql.Column(sql.String, nullable=False, default=1)
    data = sql.Column(sql.String)
    c = orm.relation('C', uselist=False, cascade='all,delete-orphan')
    __mapper_args__ = {'version_id_col': version,
                       'version_id_generator': lambda x:uuid.uuid4().hex}

class C(T):
    __tablename__ = 'c'
    id = sql.Column(sql.String, sql.ForeignKey('p.id'), primary_key=True)
    version = sql.Column(sql.String, nullable=False, default=1)
    data = sql.Column(sql.String)
    __mapper_args__ = {'version_id_col': version,
                       'version_id_generator': lambda x:uuid.uuid4().hex}

metadata.create_all()


with DB().transaction as tx:
    tx.session.add(P(id='P1', data='P version 1'))


# scenario 1a: row-switch

db = DB()
p = db.query(P).first()
db.delete(p)
db.add(P(id='P1', data="really a row-switch"))
db.commit()

# scenario 1b: child row-switch

db = DB()
p = db.query(P).first()
p.c = C(data='child version 1')
db.commit()

db = DB()
p = db.query(P).first()
p.c = C(data='child row-switch')
db.commit()

print "row-switch OK"


# scenario 2
db1 = DB()
p1 = db1.query(P).first()

db2 = DB()
p2 = db2.query(P).first()

db1.delete(p1)
db1.commit()
db1.add(P(id='P1', data='P version 2'))
db1.commit()

p2.data = 'P overwritten by concurrent tx'
try:
    db2.commit()
except orm.exc.ConcurrentModificationError, e:
    print "caught concurrent modification"
else:
    p = DB().query(P).first()
    print p.id, p.data, p.version


