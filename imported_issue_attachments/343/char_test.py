"""
versions: mysql 5.0.26-standard
          sqlalchemy rev 1997
          MySQL_python-1.2.2b2

"""

import sqlalchemy as sql

engine = sql.create_engine("mysql://root@localhost/test")
meta = sql.BoundMetaData(engine)

foo = sql.Table("foo", meta, 
                sql.Column("bar", sql.CHAR(8)))

foo.create()
foo.insert().execute(bar="go")
rv = foo.select(foo.c.bar == "go").execute()
rv.fetchone()   # (Set(['go']),)

