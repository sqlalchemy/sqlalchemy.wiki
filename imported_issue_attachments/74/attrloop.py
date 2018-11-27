from sqlalchemy import *

stat = {'trace': {},
        'check': {}}

def trace_getattr(self, key):
    stat['trace'].setdefault(repr(self), {}).setdefault(key, 0)
    stat['trace'][repr(self)][key] += 1
    if not hasattr(self, '_impl'):
        raise AttributeError(key)
    return getattr(self._impl, key)

def check_getattr(self, key):
    stat['check'].setdefault(repr(self), {}).setdefault(key, 0)
    stat['check'][repr(self)][key] += 1
    if key == '_impl':
        raise AttributeError(key)
    if not hasattr(self, '_impl'):
        raise AttributeError(key)
    return getattr(self._impl, key)

def run():
    print "Create engine..."
    engine = create_engine('sqlite://filename=:memory:', echo=True)

    print "Define table..."
    people = Table('person', engine,
                   Column('id', Integer, primary_key=True),
                   Column('firstname', String),
                   Column('lastname', String))

    print "OK"

def install_trace():
    Column.__getattr__ = trace_getattr

def install_check():
    Column.__getattr__ = check_getattr

install_trace()
run()
install_check()
run()

import pprint
print "Traced:"
pprint.pprint(stat['trace'])

print "\nWith key == '_impl' check:"
pprint.pprint(stat['check'])

