from elixir import *
import sqlalchemy as sa
import unittest

db_opts = {}
db_eng = None

class MSTSTA(Entity):
  CMSTIDCD  = Field(String(3), primary_key=True)
  CMSTIDNM  = Field(String(16))
  CMSTIDDS  = Field(String(32))
  CMSTAUDT  = Field(Numeric(8,0))
  CMSTAUTM  = Field(Numeric(6,0))
  CMSTAUUS  = Field(String(24))

def setUp_dbconn():
  global db_opts, db_eng
  url = 'mssql://sa:master@127.0.0.1/TESTDB'
  db_opts['strategy'] = 'threadlocal'
  db_opts['pool_size'] = 16
  db_opts['pool_recycle'] = 900
  db_opts['max_overflow'] = 32
  db_opts['echo'] = False
  db_opts['echo_pool'] = False
  db_eng = sa.create_engine(url, **db_opts)
  metadata.bind = db_eng
  setup_all(True, checkfirst=True)

class TestMSSQLNumeric(unittest.TestCase):

  def test_1(self):
    obj = MSTSTA(
              CMSTIDCD = 'UNG',
              CMSTIDNM = 'Ungaran',
              CMSTIDDS = 'Ungaran',
              CMSTAUDT = 20090102,
              CMSTAUTM = 93000,
              CMSTAUUS = 'ADMIN'
            )
    try:
      session.save(obj)
      session.commit()
      session.close()
    except:
      session.rollback()
      raise

  def test_2(self):
    obj = MSTSTA.get('UNG')
    self.assert_(obj is not None)
    try:
      obj.CMSTAUDT = 20090103
      session.update(obj)
      session.commit()
      session.close()
    except:
      session.rollback()
      raise


if __name__ == '__main__':
  setUp_dbconn()
  unittest.main()