import re
from sqlalchemy import *

class TestMSSQLNaming(object):

  def test_schema_owner_table_naming(self):
    mssql = create_engine('mssql://')
    metadata = BoundMetaData(mssql)

    foreign_table = Table('ft', metadata,
                          Column('col1', Integer, primary_key=True),
                          Column('col2', String(40)),
                          schema='database_name',
                          owner='owner_name',
                          )

    foreign_table_select = select([foreign_table])
    foreign_table_select_statement = str(foreign_table_select.compile().statement)

    expected_pattern =\
      re.compile(r"SELECT ft_(\w{4})\.col1, ft_\1\.col2\s*FROM database_name.owner_name.ft AS ft_\1")

    assert expected_pattern.match(foreign_table_select_statement),\
           "\nExpected: %s\n  Actual: %s" %\
           (expected_pattern.pattern, foreign_table_select_statement)
