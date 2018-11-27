from sqlalchemy import *
import sqlite3
DB_NAME = 'test.db3'

def set_up_database():
    '''
    Make a simple table with one (primary key) column, and a trigger that 
    prevents deletion from the table.  Also puts a row into the table.
    '''
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.executescript('''
    DROP TABLE IF EXISTS test_table;
    CREATE TABLE test_table(name VARCHAR(10) NOT NULL PRIMARY KEY);
    CREATE TRIGGER delete_test_table
        BEFORE DELETE ON "test_table"
        FOR EACH ROW BEGIN
          SELECT RAISE(ROLLBACK, 'Cannot delete from table "test_table"');
        END;    
    INSERT INTO test_table(name) VALUES('first');
    ''')
    cursor.close()
    conn.close()
    
def test_direct_insert():
    '''
    Attempt to duplicate a primary key using direct sqlite3 access.  The
    exception message should indicate the problem, and it does:
        test_direct() insert duplicate error: column name is not unique
    '''
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute('INSERT INTO test_table(name) VALUES(?)', ('first',))
    except Exception, e:
        print 'test_direct() insert duplicate error: %s' % e
    finally:
        cursor.close()
        conn.close()

def test_direct_delete():
    '''
    Attempt to delete a row using direct sqlite3 access, but the table's
    trigger prevents all deletion.  The exception message should indicate 
    the problem, and it does:
        test_direct() deletion error: Cannot delete from table "test_table"
    '''
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute('DELETE FROM test_table WHERE name=?', ('first',))
    except Exception, e:
        print 'test_direct() deletion error: %s' % e
    finally:
        cursor.close()
        conn.close()
        
def test_sqlalchemy_insert():        
    '''
    Attempt to duplicate a primary key through SQLAlchemy.  The
    exception message should indicate the problem, and it does:
        test_sqlalchemy() insert duplicate error: (IntegrityError) column name is
        not unique u'INSERT INTO test_table (name) VALUES (?)' ['first']    
    '''
    db = create_engine('sqlite:///%s' % DB_NAME)
    metadata = MetaData(db)
    table = Table('test_table', metadata, autoload=True)
    #metadata.engine.echo = True
    insert_statement = table.insert()
    try:
        insert_statement.execute(name='first')
    except Exception, e:
        print 'test_sqlalchemy() insert duplicate error: %s' % e
   
def test_sqlalchemy_delete():        
    '''
    Attempt to delete a row through SQLAlchemy, but the table's trigger 
    prevents all deletion.  The exception message should indicate the 
    problem, BUT it displays instead:
        test_sqlalchemy() deletion error: (OperationalError) SQL logic error
        or missing database None None
    '''
    db = create_engine('sqlite:///%s' % DB_NAME)
    metadata = MetaData(db)
    table = Table('test_table', metadata, autoload=True)
    #metadata.engine.echo = True
    delete_statement = table.delete()
    try:
        delete_statement.execute(name='first')
    except Exception, e:
        print 'test_sqlalchemy() deletion error: %s' % e
        
if __name__ == '__main__':
    set_up_database()
    test_direct_insert() # Works fine.
    test_direct_delete() # Works fine.
    test_sqlalchemy_insert() # Works fine.
    test_sqlalchemy_delete() # Doesn't work correctly.