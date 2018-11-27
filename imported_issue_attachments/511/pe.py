"""

Basic use: pass a ProxyEngine to the connect() method of a
DynamicMetaData to use it as the connection.

    >>> import sqlalchemy as sa
    >>> md = sa.DynamicMetaData()
    >>> things = sa.Table('things', md, sa.Column('name', sa.String(40),
    ...                   primary_key=False))
    >>> 
    >>> pe = ProxyEngine(sa.create_engine('sqlite://'))

The ProxyEngine proxies all calls and everything is normal.

    >>> md.connect(pe)
    >>> md.create_all()
    >>> list(things.select().execute())
    []

But you can change the execute behavior by setting the ProxyConnection
attribute of a ProxyEngine, which you can do by assignment or by
subclassing ProxyEngine and including an inner ProxyConnection class
in your subclass.

    >>> pe.ProxyConnection = Timex
    >>> list(things.select().execute()) #doctest: +ELLIPSIS +NORMALIZE_WHITESPACE
    <...Connection object at ...>(...) COMPILED SELECT things.name FROM things took ...[]

An example using an inner class:

    >>> class TimexProxy(ProxyEngine):
    ...     class ProxyConnection(Timex):
    ...         pass
    >>> tpe = TimexProxy(sa.create_engine('sqlite://'))
    >>> md.connect(tpe)
    >>> md.create_all() #doctest: +ELLIPSIS +NORMALIZE_WHITESPACE
    <...Connectio...>(...) PRAGMA table_info(things) took ...
    >>> list(things.select().execute()) #doctest: +ELLIPSIS +NORMALIZE_WHITESPACE
    <...Connection object at...>(...) COMPILED SELECT things.name FROM things took ...[]
    >>> things.insert().execute(name='something') #doctest: +ELLIPSIS +NORMALIZE_WHITESPACE
    <...Connection object at...>(...) COMPILED INSERT INTO things (name) VALUES (?) took ...<...ResultProxy object at...>
    
"""
import copy
import time

class ProxyEngine:
    ProxyConnection = None
    def __init__(self, engine):
        engine = copy.copy(engine)
        self.__dict__['_engine'] = engine
        # monkey patching... ugh... must copy first, no side effects
        engine._connect = engine.connect
        engine.connect = self.connect
        engine._contextual_connect = engine.connect
        engine.contextual_connect = self.contextual_connect
    def __getattr__(self, attr):
        if attr == '_engine':
            return self.__dict__['_engine']
        elif attr == 'ProxyConnection':
            self.__dict__['ProxyConnection'] = attr
        return getattr(self.__dict__['_engine'], attr)
    def __setattr__(self, attr, val):
        if attr == 'ProxyConnection':
            self.__dict__['ProxyConnection'] = val
        else:
            setattr(self.__dict__['_engine'], attr, val)
    def compiler(self, statement, parameters, **kwargs):
        return self.dialect.compiler(statement, parameters, engine=self,
                                     **kwargs)
    def connect(self, **kwargs):
        conn = self._engine._connect(**kwargs)
        if self.ProxyConnection and not isinstance(conn, self.ProxyConnection):
            conn = self.ProxyConnection(conn)
        return conn
    def contextual_connect(self, close_with_result=False, **kwargs):
        conn = self._engine._contextual_connect(
            close_with_result=close_with_result, **kwargs)
        if self.ProxyConnection and not isinstance(conn, self.ProxyConnection):
            conn = self.ProxyConnection(conn)
        return conn

class ProxyConnection:
    def __init__(self, connection):
        self.__dict__['_connection'] = connection
    def __getattr__(self, attr):
        if attr == '_connection':
            return self.__dict__['_connection']
        return getattr(self.__dict__['_connection'], attr)
    def __setattr__(self, attr, val):
        setattr(self.__dict__['_connection'], attr, val)

class Timex(ProxyConnection):
    def execute(self, object, *arg, **kw):
        start = time.time()
        try:
            return self._connection.execute(object, *arg, **kw)
        finally:
            print "%s(%s) %s took %s" % (self, id(self), object,
                                         time.time() - start)
    def execute_compiled(self, compiled, *arg, **kw):
        start = time.time()
        try:
            return self._connection.execute_compiled(compiled, *arg, **kw)
        finally:
            print "%s(%s) COMPILED %s took %s" \
                  % (self, id(self), compiled, time.time() - start)


if __name__ == '__main__':
    import doctest
    doctest.testmod()
