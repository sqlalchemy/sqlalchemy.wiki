from sqlalchemy import *
from sqlalchemy.orm import *
import django.conf
from sqlalchemy.databases.postgres import *


metadata = MetaData("postgres://fladmin@localhost:5432/fleetinvtest")

test_table =  Table('test_table', metadata,
    Column(u'id', PGInteger(), primary_key=True, nullable=False),
    Column(u'col1', PGString(length=30, convert_unicode=False, assert_unicode=None), primary_key=False, nullable=False),
    Column(u'col2', PGString(length=30, convert_unicode=False, assert_unicode=None), primary_key=False, nullable=False, server_default=FetchedValue()))

class Test(object):
    pass


mapper(Test, test_table)


session = create_session()
session.begin()
new_row = Test()
new_row.id = 1
new_row.col1 = 'abc'
        
session.save(new_row)
session.commit()
