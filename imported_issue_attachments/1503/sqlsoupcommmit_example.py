from sqlalchemy.ext import sqlsoup

class SqlSoup(sqlsoup.SqlSoup):

    def begin(self, *args, **kw):
        return sqlsoup.Session.begin(*args, **kw)

    def commit(self, *args, **kw):
        return sqlsoup.Session.commit(*args, **kw)

    def rollback(self, *args, **kw):
        return sqlsoup.Session.rollback(*args, **kw)

if __name__ == "__main__":
    db = SqlSoup("mysql://xxxx:xxxxxxxxx@192.168.0.3/test")
    Test = db.test  # Get the table def w/o echo

    print "This does NOT commit:"
    db.bind.echo = True
    Test.insert()
    db.flush()

    print "\nBut this will commit both inserts"
    Test.insert()
    db.commit() 
