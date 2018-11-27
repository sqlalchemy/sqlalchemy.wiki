from sqlalchemy import *

# Using adodbapi
db = create_engine(r'mssql://user:password@server/database', encoding='latin1', convert_unicode=True, echo=True)
#db = create_engine('sqlite://', echo=True)

meta = BoundMetaData(db)

from random import randint
num = randint(1, 2**31)

t1_name = 't1_%d' % num
t2_name = 't2_%d' % num
t1_t2_name = 't1_t2_%d' % num

# Tables
t1 = Table(t1_name, meta,
        Column('id_t1', Integer, primary_key=True),
        Column('descricao', String(200), nullable=False, unique=True))

t2 = Table(t2_name, meta,
        Column('id_t2', Integer, primary_key=True),
        Column('descricao', String(200), nullable=False, unique=True))

t1_t2 = Table(t1_t2_name, meta,
        Column('id_t1', Integer, ForeignKey('%s.id_t1' % t1_name), primary_key=True),
        Column('id_t2', Integer, ForeignKey('%s.id_t2' % t2_name), primary_key=True),
        )

# Classes
class T1(object):
    def __init__(self, descricao, *args):
       self.descricao = descricao
       for a in args:
           self.t2s.append(T2(a))

class T2(object):
    def __init__(self, descricao):
       self.descricao = descricao

# Mappers
t1_mapper = mapper(T1, t1)
# Only occurs with lazy=False
mapper(T2, t2, properties={'t1s': relation(t1_mapper, secondary=t1_t2, lazy=False, backref='t2s')})

# Create Tables
meta.create_all()

# New Data
s = create_session(bind_to=db)
x = T1('teste de t1', 'primeiro t2', 'segundo t2')
s.save(x)
s.flush()

# Test
s.clear()
y = s.get(T1, 1)
print len(y.t2s)
