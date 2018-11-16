## Pre-Filtering Query

Illustrates how to augment Query so that it will apply a pre-defined criteria
to all SELECT statements.    The event that applies the criteria can also respond to options applied to the query via the query.execution_options() method.

This recipe is updated as of November 2018 to use the before_compile query event.

Caveats:

* The recipe currently does not work when using a bulk update or delete from 
  the Query, e.g. the query.update() or query.delete() methods

* The recipe does not work with joined eager loading.   The recipe includes
  an on-load test to ensure that no objects were loaded with the wrong flag
  in the event that joined eager loading was used.

See also [UsageRecipes/GlobalFilter](GlobalFilter).


```
#!python

from sqlalchemy import event
from sqlalchemy import inspect
from sqlalchemy.orm.query import Query
from sqlalchemy import Column, Boolean


@event.listens_for(Query, "before_compile", retval=True)
def before_compile(query):
    """A query compilation rule that will add limiting criteria for every
    subclass of HasPrivate"""

    if query._execution_options.get("include_private", False):
        return query

    for ent in query.column_descriptions:
        entity = ent['entity']
        if entity is None:
            continue
        insp = inspect(ent['entity'])
        mapper = getattr(insp, 'mapper', None)
        if mapper and issubclass(mapper.class_, HasPrivate):
            query = query.enable_assertions(False).filter(
                ent['entity'].public == True)

    return query


class HasPrivate(object):
    """Mixin that identifies a class as having private entities"""

    public = Column(Boolean, nullable=False)


# the recipe has a few holes in it, unfortunately, including that as given,
# it doesn't impact the JOIN added by joined eager loading.   As a guard
# against this and other potential scenarios, we can check every object as
# its loaded and refuse to continue if there's a problem
@event.listens_for(HasPrivate, "load", propagate=True)
def load(obj, context):
    if not obj.public and not \
            context.query._execution_options.get("include_private", False):
        raise TypeError(
            "private object %s was loaded, did you use "
            "joined eager loading?" % obj)

if __name__ == '__main__':

    from sqlalchemy import Integer, Column, String, ForeignKey, Boolean
    from sqlalchemy import create_engine
    from sqlalchemy.orm import relationship, sessionmaker
    from sqlalchemy.ext.declarative import declarative_base

    Base = declarative_base()

    class User(HasPrivate, Base):
        __tablename__ = 'user'

        id = Column(Integer, primary_key=True)
        name = Column(String)
        addresses = relationship("Address", back_populates="user")

    class Address(HasPrivate, Base):
        __tablename__ = 'address'

        id = Column(Integer, primary_key=True)
        email = Column(String)
        user_id = Column(Integer, ForeignKey('user.id'))

        user = relationship("User", back_populates="addresses")

    engine = create_engine('sqlite://', echo=True)
    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)

    sess = Session()

    sess.add_all([
        User(name='u1', public=True,
             addresses=[
                 Address(email='u1a1', public=True),
                 Address(email='u1a2', public=True)]),
        User(name='u2', public=True,
             addresses=[
                 Address(email='u2a1', public=False),
                 Address(email='u2a2', public=True)]),
        User(name='u3', public=False,
             addresses=[
                 Address(email='u3a1', public=False),
                 Address(email='u3a2', public=False)]),
        User(name='u4', public=False,
             addresses=[
                 Address(email='u4a1', public=False),
                 Address(email='u4a2', public=True)]),
        User(name='u5', public=True,
             addresses=[
                 Address(email='u5a1', public=True),
                 Address(email='u5a2', public=False)])
    ])

    sess.commit()

    # now querying Address or User objects only gives us the public ones
    for u1 in sess.query(User):
        assert u1.public

        # the addresses collection will also be "public only", which works
        # for all relationship loaders **except** for joinedload()
        for address in u1.addresses:
            assert address.public

    # works for columns too
    cols = sess.query(User.id, Address.id).join(User.addresses).\
        order_by(User.id, Address.id).all()
    assert cols == [(1, 1), (1, 2), (2, 4), (5, 9)]

    cols = sess.query(User.id, Address.id).join(User.addresses).\
        order_by(User.id, Address.id).execution_options(include_private=True).\
        all()
    assert cols == [
        (1, 1), (1, 2), (2, 3), (2, 4), (3, 5),
        (3, 6), (4, 7), (4, 8), (5, 9), (5, 10)]

    # count all public addresses
    assert sess.query(Address).count() == 5

    # count all addresses public and private
    assert sess.query(Address).execution_options(include_private=True).\
        count() == 10

    # load an Address that is public, but its parent User is private
    a1 = sess.query(Address).filter_by(email='u4a2').first()

    # assuming the User isn't already in the Session, it returns None
    assert a1.user is None

    # however, if that user is present in the session, then a many-to-one
    # does a simple get() and it will be present
    sess.expire(a1, ['user'])
    u1 = sess.query(User).filter_by(name='u4').\
        execution_options(include_private=True).first()
    assert a1.user is u1
```