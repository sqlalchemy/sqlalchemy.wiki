import unittest
import cx_Oracle
import random

class OracleTwoPhaseTest(unittest.TestCase):
    # alter this for local environment
    owner = 'scott'

    def _connect(self):
        # alter this for local environment
        return cx_Oracle.connect(self.owner, 'tiger', 'localhost:1521/xe',
                                            twophase=True)

    def _fixture_connection(self):
        self.conn = self._connect()
        return self.conn

    def setUp(self):
        setup_conn = self._connect()
        cursor = setup_conn.cursor()

        # checking for table here as the test suite will fail
        # to drop the table on a prior failed run.
        cursor.execute("SELECT table_name FROM all_tables "
                     "WHERE table_name = :name AND owner = :owner",
                    {'owner': self.owner.upper(), 'name': 'TEST'})

        if cursor.fetchone():
            cursor.execute("drop table test")

        cursor.execute("create table test (data varchar2(200))")
        cursor.close()
        setup_conn.close()

    def tearDown(self):
        # can't even call close() once the "can't start a new transaction"
        # error has occurred
        # self.conn.begin() #  -> succeeds
        # self.conn.rollback()  # -> fails with ORA 24776
        self.conn.close()  # -> fails with ORA 24776
        self.conn = None

        setup_conn = self._connect()
        cursor = setup_conn.cursor()
        cursor.execute("drop table test")
        cursor.close()
        setup_conn.close()

    def _run_traditional_dbapi_transaction(self, conn):
        """Run a standard DBAPI interaction on the given connection.

        Consists of two execute() calls and two commit() calls.

        """

        cursor = conn.cursor()
        cursor.execute("insert into test (data) values ('somedata')")
        cursor.close()
        conn.commit()

        cursor = conn.cursor()
        cursor.execute("delete from test")
        cursor.close()
        conn.commit()

    def test_plain_run(self):
        """Run the 'traditional' DBAPI interaction by itself."""

        conn = self._fixture_connection()
        self._run_traditional_dbapi_transaction(conn)

    def test_run_after_plain_begin(self):
        """Run the 'traditional' DBAPI interaction after a successful
        explicit begin()/execute()/commit() sequence.

        """

        conn = self._fixture_connection()
        conn.begin()
        cursor = conn.cursor()
        cursor.execute("insert into test (data) values ('somedata')")
        cursor.close()
        conn.commit()
        self._run_traditional_dbapi_transaction(conn)

    def test_run_after_twophase_begin(self):
        """Run the 'traditional' DBAPI interaction after a successful
        explicit *two-phase* begin(*xid)/execute()/prepare()/commit() sequence.

        The connection is in a permanent association with the XID afterwards;
        once the "ORA-24776: cannot start a new transaction" occurs, the
        connection is no longer usable.

        """

        conn = self._fixture_connection()
        id = random.randint(0, 2 ** 128)
        xid = (0x1234, "%032x" % id, "%032x" % 9)

        conn.begin(*xid)
        cursor = conn.cursor()
        cursor.execute("insert into test (data) values ('somedata')")
        cursor.close()
        if conn.prepare():
            conn.commit()
        self._run_traditional_dbapi_transaction(conn)


if __name__ == '__main__':
    unittest.main()
