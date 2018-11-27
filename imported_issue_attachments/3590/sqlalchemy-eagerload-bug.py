from __future__ import print_function

from sqlalchemy import Column, Integer, ForeignKey, String, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import eagerload, relationship, sessionmaker

Base = declarative_base()
engine = create_engine('sqlite:///:memory:')
Session = sessionmaker(bind=engine)


class Foo(Base):
    __tablename__ = 'foo'

    id = Column(Integer, primary_key=True)
    value = Column(String(50))
    bars = relationship('Bar', back_populates='foo', lazy='noload')


class Bar(Base):
    __tablename__ = 'bar'

    id = Column(Integer, primary_key=True)
    foo_id = Column(ForeignKey('foo.id'))
    foo = relationship('Foo', back_populates='bars', lazy='noload')


def initialize():
    Base.metadata.create_all(engine)

    session = Session()
    f = Foo(value='foobar')
    b = Bar(foo=f)
    session.add(b)
    session.commit()
    session.close()

if __name__ == '__main__':
    initialize()

    session = Session()

    bar = session.query(Bar).one()
    print('Foo should be None - ', bar, bar.foo)

    bar_with_foo_query = session.query(Bar).options(eagerload(Bar.foo))

    bar_missing_foo = bar_with_foo_query.one()
    print('Foo is incorrectly None - ', bar_missing_foo, bar_missing_foo.foo)

    # invalidate the session cache to force it to reload
    session.close()

    bar_with_foo = bar_with_foo_query.one()
    print('Foo is loaded correctly - ', bar_with_foo, bar_with_foo.foo)
