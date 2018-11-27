from elixir import *
import timeit

def test():
    global A

    NUM_FIELDS = 100
    NUM_RECORDS = 1000

    class A(Entity):
        pass

    for f_num in range(NUM_FIELDS):
        setattr(A, "field%d" % f_num, Field(String))

    metadata.bind = 'sqlite://'
    #metadata.bind.echo = True
    setup_all(True)

    # inserts
    for r_num in range(NUM_RECORDS):
        a = A()
        for f_num in range(NUM_FIELDS):
            setattr(a, "field%d" % f_num, u"value%d" % f_num)

    session.commit()
    session.expunge_all()

    print "insert complete"

    #print timeit.repeat("[tuple(row) for row in A.table.select().execute().fetchall()]",
    print timeit.repeat("A.query.all()",
                        "from __main__ import A",
                        number=10, repeat=5)

# the format of the table below is:
# F(num fields)/R(num records) (num iterations) => timing before patch/timing after patch (ratio)

# ==== SQL ====

# Unicode

# F10/R100(500) => 2.11/1.43 (1.48 !)

# String

# F10/R100(500) => 1.76/1.00 (1.76 !)
# F100/R1000(20) => 4.70/2.05 (2.29 Yay!)

# ==== ORM ====

# String

# F100/R1000(10) => 4.89/3.67 (1.33)
# F10/R1000(50) => 4.94/4.15 (1.19)
# F10/R100(500) => 5.46/4.63 (1.18)

# Unicode

# F100/R1000(10) => 5.83/4.77 (1.22)
# F10/R100(500) => 5.90/5.18 (1.13)
# F10/R10(5000) => 11.22/10.52 (1.07)

if __name__ == '__main__':
    test()
