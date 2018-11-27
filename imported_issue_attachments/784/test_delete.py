from sqlalchemy import Table, Integer, String, Column
from sqlalchemy import MetaData, create_engine
from sqlalchemy.orm import scoped_session, sessionmaker, mapper
import pyodbc

#dburi = "sqlite:///:memory:"
dburi = "mssql://sa:somepassword@localhost/testdb"

module = None
if dburi.startswith('mssql'):
    module = pyodbc
    #module = None
    print "setting module to %s" % module

metadata = MetaData()

if not module:
    engine = create_engine(dburi)
else:
    engine = create_engine(dburi, module=module, echo=True)

someitem_table = Table('test_delete', metadata,
        Column('id', Integer, primary_key=True),
        Column('field1', String(15))
        )

class SomeItem(object): pass

mapper(SomeItem, someitem_table)

metadata.bind = engine
metadata.create_all()

session = scoped_session(sessionmaker(autoflush=True, transactional=False))



si = SomeItem()
si.field1 = '333'

session.save(si)

newsi = session.query(SomeItem).filter(SomeItem.field1=='333').first()
session.delete(newsi)
session.flush()

