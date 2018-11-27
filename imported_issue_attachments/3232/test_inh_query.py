

import datetime
from sqlalchemy import create_engine, Integer, Float, Boolean
from sqlalchemy.orm import sessionmaker, aliased
from test_inh_def import *
 
engine = create_engine("postgresql://bkoz:bkoz@localhost:5432/test", echo=False)

# create a Session
Session = sessionmaker(bind=engine)
session = Session()

st1 = Struc('struc1')
in2 = Data('in2')
st2 = Struc('struc2')
st3 = Struc('struc3')
in4 = Data('in4')
out1 = Data('out1')
out2 = Data('out2')
out3 = Data('out3')
calc1 = Calc('calc1')
calc2 = Calc('calc2')
calc3 = Calc('calc3')

e1 = Link(st1, calc1)
e2 = Link(st1, calc2)
e3 = Link(in2, calc1)
e4 = Link(in2, calc2)
e5 = Link(calc1, out1)
e6 = Link(calc2, out2)

e7 = Link(st3, calc3)
e8 = Link(in4, calc3)
#e9 = Link(calc3, out3)

session.add_all([st1, st2, in2, st3, in4, calc1, calc2, calc3, out1, out2, out3])
#session.commit()

#           ---------- TESTS --------------
q1 = session.query(Struc)
#print str(q1)
print "q1---", q1.all()


q2 = session.query(Struc).join(Link.start_node)
#print str(q2)
print "q2---", q2.all()


#correct and discriminator is checked
q3 = session.query(Struc).\
    join(Link.start_node).\
    join(Link.end_node.of_type(Calc), aliased=True)
#print str(q3)
#print "q3---", q3.all()


# wrong query, but does not check discriminator on last join
q4 = session.query(Struc).\
    join(Link.start_node, aliased=True).\
    join(Calc.out_links, aliased=True)
#print str(q4)
#print "q4---", q4.all()


#this query is just wrong
q5 = session.query(Struc).\
    join(Struc.out_links).\
    join(Calc.in_links, aliased=True)
#print str(q5)
#print "q5---", q5.all()


#this is correct and discriminator is checked
q6 = session.query(Struc).\
    join(Struc.out_links).\
    join(Link.end_node.of_type(Calc), aliased=True)
print str(q6)
print "q6---", q6.all()


#works correctly
q7 = session.query(Struc).\
    join(Struc.out_links).\
    join(Link.end_node.of_type(Calc), aliased=True).\
    join(Calc.out_links, aliased=True, from_joinpoint=True)
print str(q7)
print "q7---", q7.all()


# this one does not check discriminator of last joined node unless 'from_joinpoint = False', but then the alias is wrong
q8 = session.query(Struc).\
    join(Struc.out_links).\
    join(Link.end_node.of_type(Calc), aliased=True, from_joinpoint=False).\
    join(Calc.out_links, aliased=True, from_joinpoint=True).\
    join(Link.end_node.of_type(Data), aliased=True, from_joinpoint=True).\
    filter(Data.name.contains("out1"))

print str(q8)
print "q8---", q8.all()


# When we try to do two-argument joins, strange discriminator logic in SQL
q9 = session.query(Struc).\
    join(Link, Link.start_id == Struc.id).\
    join(Calc, Calc.id == Link.end_id).\
    join(Link, Link.start_id == Calc.id).\
    join(Data, Data.id == Link.end_id)
print str(q9)
print "q9---", q9.all()
