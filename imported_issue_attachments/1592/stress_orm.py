from sqlalchemy import *
from sqlalchemy.orm import *
import timeit

def avgdev(values, comparison):
    return sum(value - comparison for value in values) / len(values)

def nicer_res(values):
    print values
    min_time = min(values)
    return round(min_time, 2), round(avgdev(values, min_time), 2)

metadata = MetaData('sqlite://')

NUM_FIELDS = 10
NUM_RECORDS = 10

test_table = Table('test', metadata,
    Column('id', Integer, primary_key=True),
    *[Column("field%d" % fnum, String)
      for fnum in range(NUM_FIELDS)])
metadata.drop_all()
metadata.create_all()

def insert():
    test_table.insert().execute(
        [dict(("field%d" % fnum, u"value%d" % fnum) for fnum in range(NUM_FIELDS))
         for r_num in range(NUM_RECORDS)]
    )

class Test(object):
    pass

mapper(Test, test_table)

# ...
insert()
print "insert complete"

Session = sessionmaker()
session = Session()
q = session.query(Test)

print "%s (%s)" % nicer_res(timeit.repeat("q.all()",
                                          "from __main__ import q",
                                          number=800, repeat=5))

#F100/R1000(10)
#3.78/3.01 ~ 1.26!

#F10/R1000(40)
#3.34/2.91 ~ 1.15

#F10/R100(200)
#1.83/1.61 ~ 1.14
#    /1.58 ~ 1.16 with simplified init_metadata
#    /1.60 ~ 1.15? simpl init + clean _process_row

#F10/R10(800)
#1.51/1.42 ~ 1.06
#    /1.36 with simplified init_metadata

