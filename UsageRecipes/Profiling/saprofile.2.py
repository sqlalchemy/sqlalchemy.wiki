from sqlalchemy.engine import Connection
from time import time

__all__ = ['profiled_statements', 'enable_profiling']

profiled_statements = {}

def _time(fn):
    start = time()
    fn()
    end = time()
    return end - start

# wrap _cursor_execute, _cursor_executemany w/ timing code
o1, o2 = Connection._cursor_execute, Connection._cursor_executemany
def _cursor_execute(self, c, statement, *args, **kwargs):
    t = _time(lambda: o1(self, c, statement, *args, **kwargs))
    profiled_statements[statement] = profiled_statements.get(statement, 0) + t
def _cursor_executemany(self, c, statement, *args, **kwargs):
    t = _time(lambda: o2(self, c, statement, *args, **kwargs))
    profiled_statements[statement] = profiled_statements.get(statement, 0) + t

# I tried to enable profiling on a per-engine level before resorting to this
# hack. (Monkey-patching classes by scanning the gc! Woot!) 
# 
# Per-engine profile turns out to totally not work because there's so many
# layers of "clever" stuff going on (well, primarily PoolConnectionProvider
# returning proxies instead of real Connections) that it's really impossible to
# decorate Connections in a general manner by relying on engine.connection_provider.
# Too bad, because it was rather more elegant.
def enable_profiling():
    import gc
    for o in gc.get_objects():
        if isinstance(o, type):
            if o == Connection or Connection in o.__bases__:
                o._cursor_execute = _cursor_execute
                o._cursor_executemany = _cursor_executemany
    
