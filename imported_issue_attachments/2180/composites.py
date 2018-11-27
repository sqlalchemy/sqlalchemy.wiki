from sqlalchemy import orm, types, Column, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.ext.mutable import MutableComposite

Base = declarative_base()

class Point(MutableComposite):
    def __init__(self, x):
        self.x = x

    def __setattr__(self, key, value):
        object.__setattr__(self, key, value)
        self.changed()

    def __composite_values__(self):
        return (self.x,)


class SomeClass(Base):
    __tablename__ = 'some_table'

    id = Column(types.Integer, primary_key=True)
    point = orm.composite(Point, Column("x", types.Integer))


class OtherClass(SomeClass):
    pass


def test():
    Base.metadata.bind = create_engine('sqlite://')
    Base.metadata.create_all()
    Session = orm.sessionmaker(Base.metadata.bind)
    session = Session()

    b = SomeClass(x=5)
    session.add(b)
    session.commit()

    assert b.point.x == 5

    b.point.x = 7
    assert b.point.x == 7

    session.commit()
    assert b.point.x == 7

    print "Base Class OK"

    s = OtherClass(x=5)
    session.add(s)
    session.commit()

    assert s.point.x == 5

    s.point.x = 7
    assert s.point.x == 7

    session.commit()
    assert s.point.x == 7       # AssertionError

    print "Subclass OK"

test()