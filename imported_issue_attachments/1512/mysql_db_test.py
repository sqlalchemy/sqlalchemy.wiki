import MySQLdb
db=MySQLdb.connect(passwd="xxx",user='xxx',use_unicode=False)
c=db.cursor()
# set this to create a test db
create_db=True
# set this to drop the db automatically
drop_db=True
if create_db:
    c.execute('CREATE DATABASE test;')
    c.execute('use test;')
    c.execute('CREATE TABLE test_table ( testcolumn VARCHAR(100));')
    entry_count=999999
    test_string=u'ddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd'
    for i in range(entry_count):
        c.execute('INSERT INTO test_table VALUES (%s)',test_string)
    print 'inserting finished'
else:
    c.execute('use test;')
for i in range(10):
    print 'selecting'
    c.execute('SELECT * FROM test_table;')
    erg=c.fetchall()
    del erg
if drop_db:
    c.execute('drop database test;')
c.close()
