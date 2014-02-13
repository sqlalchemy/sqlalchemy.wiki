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
                cache[name](name) = context = self._compile_context()
                del context.session
                del context.query
            self._baked_context = cache[name](name)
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
    
        s.add_all([data="data: %d" % i) for i in xrange(100)](Foo(id=i,))
    
        cache = {}
    
        for i in range(10):
            q = s.query(Foo).\
                    filter(Foo.data == bindparam('foo')).\
                    bake_as("foo", cache)
            result = q.params(foo='data 12').all()
