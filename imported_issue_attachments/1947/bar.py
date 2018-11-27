#!/usr/bin/python
# -*- coding: iso-8859-15 -*-
"""
The class returned by declarative_base is DeclarativeMeta, it does not call
super in its __init__

class DeclarativeMeta(type):
    def __init__(cls, classname, bases, dict_):
        if '_decl_class_registry' in cls.__dict__:
            return type.__init__(cls, classname, bases, dict_)

        _as_declarative(cls, classname, cls.__dict__)
        return type.__init__(cls, classname, bases, dict_)

    def __setattr__(cls, key, value):
        if '__mapper__' in cls.__dict__:
            if isinstance(value, Column):
                _undefer_column_name(key, value)
                cls.__table__.append_column(value)
                cls.__mapper__.add_property(key, value)
            elif isinstance(value, ColumnProperty):
                for col in value.columns:
                    if isinstance(col, Column) and col.table is None:
                        _undefer_column_name(key, col)
                        cls.__table__.append_column(col)
                cls.__mapper__.add_property(key, value)
            elif isinstance(value, MapperProperty):
                cls.__mapper__.add_property(
                                        key, 
                                        _deferred_relationship(cls, value)
                                )
            else:
                type.__setattr__(cls, key, value)
        else:
            type.__setattr__(cls, key, value)

"""
from sqlalchemy import *
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

engine = create_engine("sqlite://")
Base.metadata.bind = engine

class A(Base):
    __tablename__ = "a"
    __mapper_args__ = {'polymorphic_identity': 'a'}
    descriminator = Column('type', String(50))
    __mapper_args__ = {'polymorphic_on': descriminator}
    
    id = Column(Integer, primary_key=True)

    def __init__(self):
        super(A, self).__init__()

class BMixin(object):
    foo = None
    
    def __init__(self):
        print("Init for BMixin called!")
        super(BMixin, self).__init__()
        self.foo = []

class C(A, BMixin):
    __tablename__ = "c"
    __mapper_args__ = {'polymorphic_identity': 'c'}
    
    id = Column(Integer, ForeignKey('a.id'), primary_key=True)

    def __init__(self):
        super(C, self).__init__()

class D(BMixin, A):
    __tablename__ = "d"
    __mapper_args__ = {'polymorphic_identity': 'd'}
    
    id = Column(Integer, ForeignKey('a.id'), primary_key=True)

    def __init__(self):
        super(D, self).__init__()

Base.metadata.create_all()


# Now for regular python objects
class E(object):
    def __init__(self):
        super(E, self).__init__()

class FMixin(object):
    foo = None
    
    def __init__(self):
        print("Init for EMixin called!")
        self.foo = []
        super(FMixin, self).__init__()

class G(E, FMixin):
    def __init__(self):
        super(G, self).__init__()

c = C()
print("foo for c: {0}".format(c.foo)) # no __init__ called for mixin

d = D()
print("foo for d: {0}".format(d.foo)) # works, __init__ for mixin called

g = G()
print("foo for g: {0}".format(g.foo)) # works, standard behavior

