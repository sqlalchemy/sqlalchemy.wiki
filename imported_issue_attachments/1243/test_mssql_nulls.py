import logging

logging.basicConfig()
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)

import unittest

import sqlalchemy as sa
from sqlalchemy.databases.mssql import MSSQLDialect_pyodbc

class TestMSSQLNullColumns(unittest.TestCase):

    def setUp(self):
        self.column = sa.Column('test_column', sa.types.Integer)
        
    def test_that_mssql_default_nullability_emits_null(self):
        schemagenerator = \
            MSSQLDialect_pyodbc().schemagenerator(MSSQLDialect_pyodbc(), None)
        column_specification = \
            schemagenerator.get_column_specification(self.column)
        assert "test_column INTEGER NULL" == column_specification, \
               column_specification

    def test_that_mssql_specified_nullable_emits_null(self):
        schemagenerator = \
            MSSQLDialect_pyodbc().schemagenerator(MSSQLDialect_pyodbc(), None)
        self.column.nullable = True
        column_specification = \
            schemagenerator.get_column_specification(self.column)
        assert "test_column INTEGER NULL" == column_specification, \
               column_specification

    def test_that_mssql_specified_not_nullable_emits_not_null(self):
        schemagenerator = \
            MSSQLDialect_pyodbc().schemagenerator(MSSQLDialect_pyodbc(), None)
        self.column.nullable = False
        column_specification = \
            schemagenerator.get_column_specification(self.column)
        assert "test_column INTEGER NOT NULL" == column_specification, \
               column_specification

unittest.main()
