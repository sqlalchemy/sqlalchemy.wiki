import sqlalchemy
from contextlib import contextmanager
import tempfile
import kinterbasdb

@contextmanager
def testing_database(echo = False):
    """
    This is just a context manager that provides an empty
    firebird database to run against
    """
    path = tempfile.mktemp()
    sql = "create database 'localhost:%s' user 'sysdba' password 'masterkey'" % path
    connection = kinterbasdb.create_database(sql)
    database = sqlalchemy.create_engine(
        'firebird://sysdba:masterkey@localhost/%s' % path, echo = echo)

    yield database

    database.dispose() # close connection pool

    connection.drop_database()

with testing_database() as db:
    metadata = sqlalchemy.MetaData()
    cow = sqlalchemy.Table('Cow', metadata,
        sqlalchemy.Column('weight', sqlalchemy.Float),
    )
    metadata.create_all(db)
    db.execute(cow.insert(), weight = float('inf'))
