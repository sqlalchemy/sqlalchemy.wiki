#!/usr/bin/env python2.4 
from tables import *

class TestImport:
    
    def test_setup(self):

        #add two rooms for testing
        self.r1 = Room('101')
        self.r2 = Room('102')
        ctx.current.flush()
        #add a bunch of jacks
        self.total = 0
        for x in range(10):
            n =  "1-1%02dA" % x
            print "adding", n
            self.r1.add_jack(n)
            self.total +=1

        self.r1.refresh()
        self.r2.refresh()

    def test_move(self):
        moved = 0
        for j in self.r1.jacks:
            print "Moving %s to %s" % (j, self.r2)
            j.change_room(self.r2)
            moved +=1

        assert moved == self.total
 
if __name__ == "__main__":
    t = TestImport()
    t.test_setup()
    t.test_move()
