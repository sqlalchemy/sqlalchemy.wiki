WriteableTuple
==============


The tuples returned by the `Query` object act like Python named tuples, and do not accept additional attributes.  This contract was broken before version 1.0.5 and some people were assigning attributes.

If you'd like the tuples returned by Query to be writable, they can be wrapped on output using a `Query` subclass as below.

```
#!python

from sqlalchemy.orm.query import Query


class WritableKeyedTuple(object):
    def __init__(self, elem):
        self._elem = elem

    # TODO: this is slow, come up with a faster object
    # that is still writable.
    def __getattr__(self, key):
        return getattr(self._elem, key)

    def __repr__(self):
        inner = [
            (key, getattr(self._elem, key))
            for key in self._elem.keys()
        ]
        outer = [
            (key, getattr(self, key))
            for key in dir(self) if not key.startswith("_")
        ]
        return "WritableKeyedTuple(%s)" % (
            ", ".join(
                "%s=%s" % (key, value) for
                (key, value) in inner + outer
            )
        )


class WritableTupleQuery(Query):
    def __iter__(self):
        it = super(WritableTupleQuery, self).__iter__()

        cdesc = self.column_descriptions
        if len(cdesc) > 1 or not isinstance(cdesc[0]['type'], type):
            return (
                WritableKeyedTuple(elem)
                for elem in it
            )
        else:
            return it

if __name__ == '__main__':

    from sqlalchemy import create_engine, Column, Integer
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.ext.declarative import declarative_base

    Base = declarative_base()

    class A(Base):
        __tablename__ = 'a'
        id = Column(Integer, primary_key=True)
        x = Column(Integer)
        y = Column(Integer)

    e = create_engine("sqlite://", echo=True)
    Base.metadata.create_all(e)

    Session = sessionmaker(bind=e, query_cls=WritableTupleQuery)

    s1 = Session()
    s1.add_all([A(x=1, y=2), A(x=3, y=4)])
    s1.commit()

    for im_an_entity in s1.query(A):
        print im_an_entity

    for im_a_tuple in s1.query(A.x, A.y):
        im_a_tuple.supplementary = 'hi'
        print im_a_tuple

    for im_a_tuple in s1.query(A.x):
        im_a_tuple.supplementary = 'hi'
        print im_a_tuple

```
