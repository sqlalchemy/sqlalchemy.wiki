"""
    simple test case
"""

from sqlalchemy import *
from sqlalchemy.orm import *

def setup():
    # First create the tables (it would be better to use an external db)
    meta = MetaData('sqlite:///')

    person_table1 = Table('person', meta,
        Column('id', Integer, primary_key=True),
        Column('father_id', Integer, ForeignKey('person.id')),
        Column('name', Unicode(32)))

    meta.create_all()

    metadata = MetaData()
    metadata.connect(meta.bind)

    person_table = Table('person', metadata, autoload=True)

    global Person

    class Person(object):
        def __init__(self, name):
            self.name = name

    mapper(Person, person_table, properties={
        'children': relation(Person, uselist=True, 
                             backref=backref('father', uselist=False, 
                                             remote_side=[person_table.c.id]))
    })


def teardown():
    pass
    
#-----------

class TestAutoload(object):
    def test_autoload_selfref(self):
        grampa = Person(name="Abe")
        homer = Person(name="Homer")
        bart = Person(name="Bart")
        lisa = Person(name="Lisa")
       
        grampa.children.append(homer)
        homer.children.append(bart)
        lisa.father = homer

        sess = create_session()
        for obj in (grampa, homer, bart, lisa):
            sess.save(obj)

        sess.flush()
        sess.clear()
        
        p = sess.query(Person).filter_by(name="Homer").one()
        print p
        name = p.name
        father = p.father
        father_name = father.name
        print "%s is %s's child." % (name, father_name)
#        print "%s is %s's child." % (p.name, p.father.name)
        print "His children are: %s." % (
                " and ".join(c.name for c in p.children))
        
        assert p in p.father.children
        assert p.father is sess.query(Person).filter_by(name="Abe").one()
        assert p is sess.query(Person).filter_by(name="Lisa").one().father


if __name__ == '__main__':
    setup()

    test = TestAutoload()
    test.setup()
    test.test_autoload_selfref()
    test.teardown()
    teardown()
