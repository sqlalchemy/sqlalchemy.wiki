import unittest
from sqlalchemy import create_engine

from sqlalchemy.types import Float
from sqlalchemy.sql.expression import select, cast
from sqlalchemy.sql import literal_column

ECHO = True

class TestSqlite(unittest.TestCase):

    def setUp(self):
        self.db = create_engine('sqlite://', echo=ECHO)

    def test_cast_int_to_float(self):
        inner_exp = literal_column('2')
        outer_exp = cast(inner_exp + 4, Float)
        exp = select([outer_exp / 2.0])
        result = self.db.execute(exp).first()
        val = result[0]
        # (2 + 4) / 2 = 3
        self.assertEquals(int(val), 3)

class TestMySQL(TestSqlite):

    def setUp(self):
        # mysql -uroot -e 'create database testdb'
        args = {
            'user': 'root',
            'pass': '',
            'database': 'testdb',
        }
        url = 'mysql://%(user)s:%(pass)s@localhost/%(database)s' % args
        self.db = create_engine(url, echo=ECHO)

if __name__ == "__main__":
    unittest.main()

