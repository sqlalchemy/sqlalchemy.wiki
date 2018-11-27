import sys

import sqlalchemy as SA

engine = SA.create_engine(sys.argv[1])
meta = SA.BoundMetaData(engine)
engine.echo = True


try:
    engine.execute("drop table tether_egg")
except:
    pass

try:
    engine.execute("drop table tether_spam")
except:
    pass

engine.execute("""\
create table tether_spam (id int primary key, name varchar(10))
""")

engine.execute("""\
create table tether_egg (id int primary key, version int, spam_id int references tether_spam(id), name varchar(10))
""")

# spam entry 'a' has egg entries for 'c' versions 1 and 2.
# spam entry 'b' has egg entries for 'd' versions 1 and 2.
# spam entry 'e' has no egg entries.
engine.execute("insert into tether_spam values(1, 'a')")
engine.execute("insert into tether_spam values(2, 'b')")
engine.execute("insert into tether_spam values(3, 'e')")
engine.execute("insert into tether_egg values(1, 1, 1, 'c')")
engine.execute("insert into tether_egg values(2, 2, 1, 'c')")
engine.execute("insert into tether_egg values(3, 1, 2, 'd')")
engine.execute("insert into tether_egg values(4, 2, 2, 'd')")

class Egg(object):
    pass

tegg = SA.Table("tether_egg", meta, autoload = True)
SA.mapper(Egg, tegg)

class Spam(object):
    pass

tspam = SA.Table("tether_spam", meta, autoload = True)
SA.mapper(Spam, tspam, properties = dict(eggs = SA.relation(Egg,lazy=False)))

sess = SA.create_session()

result = sess.query(Spam).select()
print "Unconstrained select()"
for sp in result:
    print "Spam", sp.name
    for eg in sp.eggs:
        print "    Egg", eg.name, "version", eg.version

result = sess.query(Spam).select_by(version = 2)
print
print "select_by(version = 2)"
for sp in result:
    print "Spam", sp.name
    for eg in sp.eggs:
        print "    Egg", eg.name, "version", eg.version

