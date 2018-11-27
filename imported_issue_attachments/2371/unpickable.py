# sqlalchemy exceptions are unpickable, therefore, they cannot be used in
# multiprocessing.
# See http://bugs.python.org/issue13751 and
# http://stackoverflow.com/questions/8785899/hang-in-python-script-using-sqlalchemy-and-multiprocessing
#
# Tested with:
# In [2]: sqlalchemy.__version__
# Out[2]: '0.7.1'

import cPickle
import sqlalchemy.exc

goodExc = Exception('hello')

# all these exceptions are bad: their ctors all require >1 param
# badExc = sqlalchemy.exc.ProgrammingError('hello', {}, None)
# badExc = sqlalchemy.exc.DatabaseError('hello', {}, None)
# badExc = sqlalchemy.exc.DBAPIError('hello', {}, None)
badExc = sqlalchemy.exc.StatementError('hello', {}, None, None)

# this SQLAlchemy exception is fine (1 param in ctor)
# goodExc = sqlalchemy.exc.SQLAlchemyError('hello')

# ok
print cPickle.loads(cPickle.dumps(goodExc))
# raises TypeError
print cPickle.loads(cPickle.dumps(badExc))
