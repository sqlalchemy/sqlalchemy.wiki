from sqlalchemy import __version__ as sqlalchemy_version

print 'SQLAlchemy version "%s"' % sqlalchemy_version

from sqlalchemy import *
from sqlalchemy.orm import *

meta = MetaData()

samples = Table('sampl',meta,
    Column('id', Integer, primary_key=True),
    Column('a', Float)
)

valid = Table('valid',meta,
    Column('id', Integer, primary_key=True),
    Column('sample_id', Integer, ForeignKey('sampl.id'), nullable=False),
)

class Sample(object):
    def __init__(self, id): 
        self.id = id
        self.a = 1.0


class Valid(object):
    def __init__(self, id):
        self.id = id

mapper(Sample, samples, properties= {
    'valid' : relation(Valid, backref='sample', uselist=False)}
) 
mapper(Valid, valid)

meta.bind = 'sqlite:///' 
meta.create_all()

Session = sessionmaker(autoflush=False, transactional=False,
                        bind=meta.bind)


# Populate the database with 5 samples, of which first three are valid.
sess = Session()

d = Sample(1)
sess.save(d)
d.valid = Valid(6)

d = Sample(2)
sess.save(d)
d.valid = Valid(7)

d = Sample(3)
sess.save(d)
d.valid = Valid(8)
v = d.valid

d = Sample(4)
sess.save(d)

d = Sample(5)
sess.save(d)

sess.flush()
sess.close()


meta.bind.echo = True
sess = Session()
q = sess.query(Sample).filter(Sample.valid==None)
for s in q:
    print s.id

sess.close()
