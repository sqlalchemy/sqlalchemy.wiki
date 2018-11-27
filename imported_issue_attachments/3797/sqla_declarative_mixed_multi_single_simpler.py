# coding: utf-8

"""Mixed single/multitable inheritance bug demo

Scenario:

    * `User` extends `BaseUser` (multi table)
    * A `User` has a collection of one or more `Thing` objects
    * `SubUser` extends `User` (single table), adding a single column

The scenario fails with this exception::

    AttributeError: Neither 'Column' object nor 'Comparator' object has an attribute 'parent'

that originates with this loop expression (`selectable.py` line 880)::

    for fk in sorted(
            b.foreign_keys,
            key=lambda fk: fk.parent._creation_order):

Digging further, `b` turns out to be the `child_selectable` used when setting
up the join condition for `Thing.owner` (`relationships.py` line 1690);
`b.foreign_keys` contains::

    set([ForeignKey('root.id'), Column('sub_user_custom_thing', Integer(), table=<user>)])

So the plain integer column `sub_user_custom_thing` has somehow ended up in the
`User` table's set of foreign keys, which leads to the symptom above.

There are several ways to get around this issue:

* specify a `primaryjoin` on the relationship `Thing.owner`, which bypasses the
  automatic construction of the join condition

* convert `SubUser` to multi table inheritance

* redefine the `Thing.owner` relationship target to `BaseUser`

* trigger class instrumentation _after_ the definition of `User` and `Thing`
  but _before_ the definition of `SubUser`. This allows the construction of the
  `Thing.owner` relationship to succeed by forcing it to happen before `User`'s
  list of foreign keys gets corrupted.

Tested with SQLAlchemy 1.0.15, 1.1.0b3, and a master checkout on 2016-09-14.

"""

from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship


engine = create_engine('sqlite:///:memory:', echo=True)
session = sessionmaker(bind=engine)()

Base = declarative_base()


FIX_BY_INSTRUMENT_BEFORE_SUBCLASS = False


class BaseUser(Base):
    __tablename__ = 'root'

    id = Column(Integer, primary_key=True)
    row_type = Column(String)

    __mapper_args__ = {
        'polymorphic_on': row_type,
        'polymorphic_identity': 'baseuser'
    }


class User(BaseUser):
    __tablename__ = 'user'

    __mapper_args__ = {
        'polymorphic_identity': 'user'
    }

    baseuser_id = Column(Integer, ForeignKey('root.id'), primary_key=True)


class Thing(Base):
    __tablename__ = 'thing'

    id = Column(Integer, primary_key=True)

    owner_id = Column(Integer, ForeignKey('user.baseuser_id'))
    owner = relationship(
        'User',
        backref='things',

        # Specifying a primaryjoin will allow relationship construction to
        # succeed
        # primaryjoin=owner_id == User.baseuser_id
    )


if FIX_BY_INSTRUMENT_BEFORE_SUBCLASS:
    session.query(BaseUser)


class SubUser(User):
    __mapper_args__ = {
        'polymorphic_identity': 'subuser'
    }

    sub_user_custom_thing = Column(Integer)


Base.metadata.create_all(engine)


# `child_selectable` when setting up join condition, relationships.py line 1690
owner_foreign_keys = Thing.owner.prop.mapper.mapped_table.foreign_keys
sub_user_column = SubUser.__table__.c.sub_user_custom_thing

print
print owner_foreign_keys
print sub_user_column in owner_foreign_keys
print

print session.query(BaseUser).count()
