#!/usr/bin/env python2.4 
from tables import *

class TestImport:
    
    def test_setup(self):
        assert Campus.select() == []
        
        self.campus   = c = Campus.add("Test")
        self.building = b = c.add_building("test_building",'tb')
        cr = b.add_room('tc1', 'test closet room')
        self.c1 = cr.add_closet('tc1','location')

        self.u = u = User.create('abc123','abc','123','abc@123.com')

    def test_make_rooms(self):
        self.r1 = self.building.add_room("101")
        self.r2 = self.building.add_room("102")
    def test_make_jacks(self):
        for x in range(50):
            n =  "1-1%02dA" % x
            print "adding", n
            self.r1.add_jack(self.u, n, self.c1)

    def test_move(self):
        for j in self.r1.jacks:
            print "Moving %s to %s" % (j, self.r2)
            j.change_room(self.u, self.r2)
 
if __name__ == "__main__":
    t = TestImport()
    t.test_setup()
    t.test_make_rooms()
    t.test_make_jacks()
    t.test_move()
