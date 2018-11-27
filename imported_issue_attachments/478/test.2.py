#!/usr/bin/env python2.4 
from tables import *

class TestImport:
    
    def test_setup(self):
        self.building = b = Building("test_building",'tb')
        b.flush()
        cr = b.add_room('tc1', 'test closet room')

        #add two rooms for testing
        self.r1 = self.building.add_room("101")
        self.r2 = self.building.add_room("102")
        #add a bunch of jacks
        for x in range(50):
            n =  "1-1%02dA" % x
            print "adding", n
            self.r1.add_jack(n)

    def test_move(self):
        for j in self.r1.jacks:
            print "Moving %s to %s" % (j, self.r2)
            j.change_room(self.r2)
 
if __name__ == "__main__":
    t = TestImport()
    t.test_setup()
    t.test_move()
