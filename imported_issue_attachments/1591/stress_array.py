from sqlalchemy import *
from sqlalchemy.dialects.postgresql.base import PGArray
import timeit
import time

def avgdev(values, comparison):
    return sum(value - comparison for value in values) / len(values)

def nicer_res(values):
    print values
    min_time = min(values)
    return round(min_time, 2), round(avgdev(values, min_time), 2)

engine = create_engine('postgresql://localhost/test')

metadata = MetaData(engine)

NUM_FIELDS = 100
NUM_RECORDS = 1000

arrtable = Table('arrtable', metadata,
    Column('id', Integer, primary_key=True),
#    Column('intarr', PGArray(Integer)),
#    Column('strarr', PGArray(Unicode), nullable=False)#,
#    Column('multiarr', PGArray(PGArray(Integer)))
    *[Column("field%d" % fnum, PGArray(Integer))
      for fnum in range(NUM_FIELDS)]
)
metadata.drop_all()
metadata.create_all()

def test_roundtrip():
    arrtable.insert().execute(intarr=(1, 2, 3), strarr=[u'abc', u'def'])
                              #multiarr=[[1, 2, 3], [4, 5, 6], [7, 8, 9]])
    results = arrtable.select().execute().fetchall()
    assert len(results) == 1
    assert results[0]['intarr'] == [1, 2, 3]
    assert results[0]['strarr'] == [u'abc', u'def']
    #assert results[0]['multiarr'] == [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    print "roundtrip ok"

def insert(delete=True):
    arrtable.insert().execute(
        [dict(("field%d" % fnum, [fnum, fnum + 1, fnum + 2])
              for fnum in range(NUM_FIELDS))
#        [dict(intarr=[1, 2, 3], strarr=[u'abc', u'def'])
          #    multiarr=[[1, 2, 3], [4, 5, 6], [7, 8, 9]])
         for r_num in range(NUM_RECORDS)]
    )
    if delete:
        arrtable.delete().execute()

def query():
    l = len([tuple(row) for row in arrtable.select().execute().fetchall()])
    assert l == NUM_RECORDS

#test_roundtrip()
print "starting inserts"

insert_times = timeit.repeat("insert()",
                             "from __main__ import insert",
                             number=1, repeat=5)

print "insert: %s (%s)" % nicer_res(insert_times)

#arrtable.delete().execute()
insert(delete=False)

print "starting queries"

query_times = timeit.repeat("query()",
                            "from __main__ import query",
                            number=2, repeat=5)

print "queries: %s (%s)" % nicer_res(query_times)

#insert 4.48/4.00 = 1.12
#2.63/2.34
#query 2.79/1.91 = 1.46
#1.41/1.01 =
