#!/usr/bin/python
# NOTE: requires python 2 due to metaclass syntax
from sqlalchemy import MetaData, Table, Column, Integer, String
from sqlalchemy.orm import mapper, configure_mappers
from sqlalchemy.orm.util import AliasedClass
from sqlalchemy.orm.interfaces import _MappedAttribute
from sqlalchemy.orm.attributes import InstrumentedAttribute

# setup the metaclass & descriptor needed for this use case

class CustomMetaClass(type):

    def __setattr__(self, attr, value):
        # allow descriptors to provide a __setclass__ method
        # to override attempts to write class attrs.
        if not attr.startswith("__"):
            for obj in self.__mro__:
                desc = obj.__dict__.get(attr)
                if desc:
                    try:
                        func = desc.__setclass__
                    except AttributeError:
                        break
                    else:
                        return func(self, value)
        super(CustomMetaClass, self).__setattr__(attr, value)

class AdaptingDescriptor(_MappedAttribute):

    def __init__(self, attr, fnorm):
        self._attr = attr
        self._proxy_attr = "_AdaptingDescriptor__Proxy" + attr
        self.fnorm = fnorm

    def __get__(self, obj, cls):
        if obj is None:
            # return sqlalchemy InstrumentedAttribute if tried to set one
            return getattr(cls, self._proxy_attr, self)
        proxy = getattr(cls, self._proxy_attr, None)
        if proxy:
            value = proxy.__get__(obj, cls)
        else:
            value = obj.__dict__.get(self._attr)
        return self.fnorm(obj, value)

    def __setclass__(self, cls, value):
        # via CustomMetaClass, intercept sqlalchemy's instrumentation
        # of the Person class, and store descriptor in a side attribute,
        # to be reported correctly via __get__
        if hasattr(value, "__get__"):
            setattr(cls, self._proxy_attr, value)
        else:
            setattr(cls, self._attr, value)

# setup orm example

metadata = MetaData()
people = Table('people', metadata,
                 Column('id', Integer, primary_key=True),
                 Column('name', String(30)),
                 )

class Person(object):
    __metaclass__ = CustomMetaClass

    name = AdaptingDescriptor("name", lambda obj, value: value.strip())

mapper(Person, people)
configure_mappers()

    # verify descriptor is still installed
assert isinstance(Person.__dict__['name'], AdaptingDescriptor)
    # but that InstrumentedAttribute is what's reported
assert isinstance(Person.name, InstrumentedAttribute)

# AliasedClass.__getattr__() doesn't handle attr containing a descriptor
# which *returns* a QueryableAttribute, which causes alias.name to be
# incorrectly constructed, leading e.g. __clause_element() to crash:
alias = AliasedClass(Person)
alias.name.__clause_element__()
