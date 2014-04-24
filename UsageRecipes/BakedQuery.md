## BakedQuery

This is an "interim" recipe which allows the construction of a `Query` object that can "bake" its statement, i.e. the query becomes fixed to the generated `select()` construct and uses a cache.   Some version of the methods here should probably be added to the `Query` itself - for now, this recipe is provided for developers who want to experiment with this technique.


    #!python
    from sqlalchemy.orm.query import Query, _generative, QueryContext
    
    class BakedQuery(Query):
        _baked_context = None
        _baked_cache = None
    
        @_generative()
        def bake_as(self, name, cache):
            """Freeze the statement used by this Query."""
    
            if name not in cache:
                cache[name] = context = self._compile_context()
                del context.session
                del context.query
            self._baked_context = cache[name]
            self._baked_cache = cache
    
        def _compile_context(self, **kw):
            if self._baked_context is not None:
                context = QueryContext.__new__(QueryContext)
                context.__dict__.update(self._baked_context.__dict__)
                context.query = self
                context.session = self.session
                # need to fix these names, urg
                context.attributes = context._attributes = context.attributes.copy()
                return context
            else:
                return super(BakedQuery, self)._compile_context(**kw)
    
        def _execute_and_instances(self, querycontext):
            if self._baked_cache is not None:
                self = self.execution_options(compiled_cache=self._baked_cache)
            return super(BakedQuery, self)._execute_and_instances(querycontext)
    
    if __name__ == '__main__':
        from sqlalchemy import Column, Integer, String, bindparam, create_engine
        from sqlalchemy.orm import Session
        from sqlalchemy.ext.declarative import declarative_base
        from sqlalchemy.ext.compiler import compiles
    
    
        Base = declarative_base()
    
        class Foo(Base):
            __tablename__ = 'foo'
            id = Column(Integer, primary_key=True)
            data = Column(String)
    
        e = create_engine('sqlite://', echo=True)
        s = Session(e, query_cls=BakedQuery)
        Base.metadata.create_all(e)
    
        s.add_all([Foo(id=i, data="data: %d" % i) for i in xrange(100)])
    
        cache = {}
    
        for i in range(10):
            q = s.query(Foo).\
                    filter(Foo.data == bindparam('foo')).\
                    bake_as("foo", cache)
            result = q.params(foo='data 12').all()



Here's a variation that lets the caller manage the caching a bit more on their own:

```
#!python

from sqlalchemy.orm.query import Query, _generative, QueryContext
class PrecompiledQuery(Query):
    _precompiled_context = None

    @_generative()
    def precompile_context(self, **kw):
        context = self._precompiled_context = super(PrecompiledQuery, self)._compile_context(**kw)
        del context.session
        del context.query

    def _compile_context(self, **kw):
        if self._precompiled_context is not None:
            # Clone the precompiled context and attach it to the current session and query
            context = QueryContext.__new__(QueryContext)
            context.__dict__.update(self._precompiled_context.__dict__)
            context.query = self
            context.session = self.session
            # need to fix these names, urg
            context.attributes = context._attributes = context.attributes.copy()
            return context
        else:
            return super(PrecompiledQuery, self)._compile_context(**kw)

if __name__ == '__main__':
    from sqlalchemy import Column, Integer, String, bindparam, create_engine
    from sqlalchemy.orm import Session
    from sqlalchemy.ext.declarative import declarative_base
    from sqlalchemy.ext.compiler import compiles


    Base = declarative_base()

    class Foo(Base):
        __tablename__ = 'foo'
        id = Column(Integer, primary_key=True)
        data = Column(String)

    e = create_engine('sqlite://', echo=True)
    s = Session(e, query_cls=PrecompiledQuery)
    Base.metadata.create_all(e)

    s.add_all([Foo(id=i, data="data: %d" % i) for i in xrange(100)])

    cache = {}

    q = s.query(Foo).\
            filter(Foo.data == bindparam('foo')).\
            precompile_context().execution_options(compiled_cache=cache)
    for i in range(10):
        result = q.params(foo='data %d'%(i,)).all()

```
