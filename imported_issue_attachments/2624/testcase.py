import datetime

from sqlalchemy.ext.declarative import declarative_base

from sqlalchemy import (
        create_engine,
        Table,
        Column,
        Integer,
        )

from sqlalchemy.orm import (
        scoped_session,
        sessionmaker,
        composite,
        )

from sqlalchemy.ext.hybrid import (
        hybrid_property,
        hybrid_method,
        )

from sqlalchemy.ext.mutable import Mutable, MutableComposite

DBSession = scoped_session(sessionmaker())
Base = declarative_base()

class Date(MutableComposite):
    @classmethod
    def coerce(cls, key, value):
        if not isinstance(value, Date):
            if isinstance(value, datetime.datetime):
                return Date(value.year, value.month, value.day)

            return MutableComposite.coerce(key, value)
        else:
            return value

    def __init__(self, year, month, day):
        if year is not None and month is not None and day is not None:
            try:
                valid = datetime.date(year, month, day)
            except:
                raise

            self.year = year
            self.month = month
            self.day = day
        else:
            self.year = self.month = self.day = None

    def __setattr__(self, key, value):
        # Set the attributes
        super(MutableComposite, self).__setattr__(key, value)

        # Alert all parents to the change
        self.changed()

    def __composite_values__(self):
        return self.year, self.month, self.day

    def __repr__(self):
        return u'<Date: year: %d month: %d day: %d>' % (self.year, self.month, self.day)

    def __eq__(self, other):
        return isinstance(other, Date) and \
                other.year == self.year and \
                other.month == self.month and \
                other.day == self.day

    def __ne__(self, other):
        return not self.__eq__(other)

class TestModel(Base):
    __table__ = Table('entries', Base.metadata,
        Column('id', Integer, primary_key=True, index=True),
        Column('year', Integer(4), server_default=None, index=True, nullable=True),
        Column('month', Integer(2), server_default=None, index=True, nullable=True),
        Column('day', Integer(2), server_default=None, index=True, nullable=True),
    )

    pubdate = composite(Date, 'year', 'month', 'day')

if __name__ == '__main__':
    engine = create_engine('sqlite://')
    DBSession.configure(bind=engine)
    Base.metadata.create_all(engine)

    test = TestModel()

    # Why does the following not work? Shouldn't it call Date.coerce() to attempt to coerce it?
    #test.pubdate = datetime.datetime.utcnow()

    test.pubdate = Date(2012, 01, 01)

    DBSession.add(test)
    DBSession.commit()

    print test.id
    print test.pubdate
    print test.year
    print test.month
    print test.day

