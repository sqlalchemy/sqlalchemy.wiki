
import sqlalchemy
e = sqlalchemy.create_engine("mysql://user:password@localhost")

while True:
  try:
    e.execute("SHOW DATABASES").close()
  except Exception, exc:
    pass
  # No connections should be checked out after executing the query.
  assert e.pool.checkedout() == 0
