from sqlalchemy.engine import Connection, ConnectionProvider
from time import time

__all__ = ['profiled_statements', 'enable_profiling', 'disable_profiling']

profiled_statements = {}

def _time(fn):
    start = time()
    fn()
    end = time()
    return end - start

# wrap _execute, _executemany w/ timing code
o1, o2 = Connection._execute, Connection._executemany
def _execute(self, c, statement, *args, **kwargs):
    t = _time(lambda: o1(self, c, statement, *args, **kwargs))
    profiled_statements[statement] = profiled_statements.get(statement, 0) + t
def _executemany(self, c, statement, *args, **kwargs):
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
                o._execute = _execute
                o._executemany = _executemany
    
