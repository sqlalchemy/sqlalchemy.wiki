# sybase.py 
# Sybase ASE, python-sybase, pyodbc support by Paul Harrington.
# Based on this code for ASA:
#    Copyright (C) 2007 Fisch Asset Management AG http://www.fam.ch
#    Coding: Alexander Houben alexander.houben@thor-solutions.ch
#
# This module is part of SQLAlchemy and is released under
# the MIT License: http://www.opensource.org/licenses/mit-license.php

"""
Database backend for Sybase ASE

 * Current support is against python-sybase: http://python-sybase.sourceforge.net/
 * and pyodbc
"""

import datetime, operator, logging

from sqlalchemy        import util, sql, schema, exc, pool
from sqlalchemy.sql    import compiler, expression
from sqlalchemy.engine import default, base
from sqlalchemy        import types as sqltypes
from sqlalchemy.sql    import operators as sql_operators,functions as sql_functions
from sqlalchemy        import MetaData, Table, Column,ForeignKeyConstraint, PrimaryKeyConstraint,Index
from sqlalchemy        import Boolean, String, Integer, SMALLINT, SmallInteger,DateTime, Numeric,CHAR, ForeignKey
from decimal           import Decimal as _python_Decimal

class SybaseNumeric(sqltypes.Numeric):
    def result_processor(self, dialect):
        if self.asdecimal:
            def process(value):
                if value is not None:
                    return _python_Decimal(str(value))
                else:
                    return value
            return process
        else:
            def process(value):
                return float(value)
            return process

    def get_col_spec(self):
        if self.scale is None:
            if self.precision is None:
                return "NUMERIC"
            else:
                return "NUMERIC(%(precision)s)" % {'precision' : self.precision}
        else:
            return "NUMERIC(%(precision)s, %(scale)s)" % {'precision': self.precision, 'scale' : self.scale}

class SybaseFloat(sqltypes.FLOAT, SybaseNumeric):
    def __init__(self, precision = 10, asdecimal = False, scale = 2, **kwargs):
        super(sqltypes.FLOAT, self).__init__(precision, asdecimal, **kwargs)
        self.scale = scale

    def get_col_spec(self):
        # if asdecimal is True, handle same way as SybaseNumeric
        if self.asdecimal:
            return SybaseNumeric.get_col_spec(self)
        if self.precision is None:
            return "FLOAT"
        else:
            return "FLOAT(%(precision)s)" % {'precision': self.precision}

    def result_processor(self, dialect):
        def process(value):
            if value is None:
                return None
            return float(value)
        if self.asdecimal:
            return SybaseNumeric.result_processor(self, dialect)
        return process

class SybaseInteger(sqltypes.Integer):
    def get_col_spec(self):
        return "INTEGER"

class SybaseUnsignedInteger(SybaseInteger):
    def get_col_spec(self):
        return "UNSIGNED INTEGER"    

class SybaseBigInteger(SybaseInteger):
    def get_col_spec(self):
        return "BIGINT"

class SybaseUnsignedBigInteger(SybaseBigInteger):
    def get_col_spec(self):
        return "UNSIGNED BIGINT"    

class SybaseTinyInteger(SybaseInteger):
    def get_col_spec(self):
        return "TINYINT"

class SybaseSmallInteger(SybaseInteger):
    def get_col_spec(self):
        return "SMALLINT"

class SybaseUnsignedSmallInteger(SybaseSmallInteger):
    def get_col_spec(self):
        return "UNSIGNED SMALLINT"    

class SybaseDateTime(sqltypes.DateTime):
    def __init__(self, *a, **kw):
        super(SybaseDateTime, self).__init__(False)

    def get_col_spec(self):
        return "DATETIME"

class SybaseSmallDateTime(SybaseDateTime):
    def get_col_spec(self):
        return "SMALLDATETIME"    

class SybaseDate(sqltypes.Date):
    def __init__(self, *a, **kw):
        super(SybaseDate, self).__init__(False)

    def get_col_spec(self):
        return "DATE"

class SybaseTime(sqltypes.Time):
    def __init__(self, *a, **kw):
        super(SybaseTime, self).__init__(False)

    def get_col_spec(self):
        return "DATETIME"

    def result_processor(self, dialect):
        def process(value):
            if value is None:
                return None
            return datetime.time(value.hour, value.minute, value.second, value.microsecond)
        return process

    def bind_processor(self, dialect):
        def process(value):
            if value is None:
                return None
            return datetime.datetime(1970, 1, 1, value.hour, value.minute, value.second, value.microsecond)
        return process

class SybaseText(sqltypes.Text):
    def get_col_spec(self):
        return "TEXT"

class SybaseUnicodeText(sqltypes.Unicode):
    def get_col_spec(self):
        return "NTEXT"    

class SybaseString(sqltypes.String):
    def get_col_spec(self):
        if self.length:
            return "VARCHAR(%(length)s)" % {'length' : self.length}
        else:
            return "VARCHAR"

class SybaseChar(sqltypes.CHAR):
    def get_col_spec(self):
        if self.length is None:
            return "CHAR"
        else:
            return "CHAR(%(length)s)" % {'length' : self.length}


class SybaseUnicodeString(sqltypes.Unicode):
    def get_col_spec(self):
        if self.length:
            return "NVARCHAR(%(length)s)" % {'length' : self.length}
        else:
            return "NVARCHAR"
        

class SybaseUnicodeChar(SybaseUnicodeString):
    def get_col_spec(self):
        if self.length is None:
            return "NCHAR"
        else:
            return "NCHAR(%(length)s)" % {'length' : self.length}

class SybaseBinary(sqltypes.Binary):
    def get_col_spec(self):
        return "IMAGE"

class SybaseBoolean(sqltypes.Boolean):
    def get_col_spec(self):
        return "BIT"

    def result_processor(self, dialect):
        def process(value):
            if value is None:
                return None
            return value and True or False
        return process

    def bind_processor(self, dialect):
        def process(value):
            if value is True:
                return 1
            elif value is False:
                return 0
            elif value is None:
                return None
            else:
                return value and True or False
        return process

class SybaseTimeStamp(sqltypes.TIMESTAMP):
    def get_col_spec(self):
        return "TIMESTAMP"

class SybaseMoney(sqltypes.TypeEngine):
    def get_col_spec(self):
        return "MONEY"

class SybaseSmallMoney(SybaseMoney):
    def get_col_spec(self):
        return "SMALLMONEY"

class SybaseUniqueIdentifier(sqltypes.TypeEngine):
    def get_col_spec(self):
        return "UNIQUEIDENTIFIER"

# A selection of *some* of the Sybase functions are defined here. The
# signatures of the functions are taken from the Sybase publication
# entitled 'Reference Manual: Building Blocks' (DOCUMENT ID:
# DC36271-01-1500-02). Most of the Sybase functions are represented by
# Python classes of the same name except for a couple where the Sybase
# naming convention seemed egregiously wrong or the Sybase function
# name clased with a Python builtin function name or -- literally --
# something that was rendered in a funny color by emacs! In other
# words, don't be surprised if a function is missing or something is
# wrong!

class index_col(sql_functions.GenericFunction):
    __return_type__ = sqltypes.String
    def __init__(self, object_name, index_id, key_number, user_id=None,**kwargs):
        super(index_col, self).__init__(self, args=(object_name, index_id, key_number,user_id), **kwargs)

class index_colorder(sql_functions.GenericFunction):
    __return_type__ = sqltypes.String
    def __init__(self, object_name, index_id, key_number, **kwargs):
        super(index_colorder, self).__init__(self, args=(object_name, index_id, key_number), **kwargs)        
        
class object_name(sql_functions.GenericFunction):
    __return_type__ = sqltypes.String
    def __init__(self, object_id, database_id=None, **kwargs):
        super(object_name, self).__init__(self, args=(object_id, database_id), **kwargs)

class user_name(sql_functions.GenericFunction):
    __return_type__ = sqltypes.String
    def __init__(self, uid, **kwargs):
        super(user_name, self).__init__(self, args=(uid), **kwargs)


class db_name(sql_functions.GenericFunction):
    __return_type__ = sqltypes.String
    def __init__(self, database_id=None, **kwargs):
        super(object_name, self).__init__(self, args=(database_id), **kwargs)

class col_name(sql_functions.GenericFunction):
    '''wrapper around Sybase col_name()'''
    __return_type__ = sqltypes.String
    def __init__(self, object_id, column_id, database_id=None, **kwargs):
        super(column_name, self).__init__(self, args=(object_id, column_id, database_id), **kwargs)                

class radians(sql_functions.ReturnTypeFromArgs):
    pass

class power(sql_functions.ReturnTypeFromArgs):
    def __init__(self, v, p, **kwargs):
        super(power, self).__init__(self, args=(v, p), **kwargs)          

class acos(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Float

class rand(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Float    

class asin(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Float

class atan(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Float

class atn2(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Float

class cos(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Float

class sin(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Float    

class degrees(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Float

class cot(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Float

class exp(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Float

class log(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Float

class log10(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Float

class pi(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Float        
    
class biginttohex(sql_functions.GenericFunction):
    __return_type__ = sqltypes.String

class inttohex(sql_functions.GenericFunction):
    __return_type__ = sqltypes.String

class rtrim(sql_functions.GenericFunction):
    __return_type__ = sqltypes.String
    
class ltrim(sql_functions.GenericFunction):
    __return_type__ = sqltypes.String        

class reverse(sql_functions.GenericFunction):
    __return_type__ = sqltypes.String        

class hextobigint(sql_functions.GenericFunction):
    __return_type__ = SybaseBigInteger

class hextoint(sql_functions.GenericFunction):
    __return_type__ = SybaseInteger

class host_name(sql_functions.GenericFunction):
    __return_type__ = sqltypes.String

class host_id(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Integer

class ceiling(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Integer

class floor(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Integer

class char(sql_functions.GenericFunction):
    __return_type__ = sqltypes.CHAR
    
class charindex(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Integer

class char_length(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Integer

class curunreservedpgs(sql_functions.GenericFunction):
    '''Returns the number of free pages in the specified disk piece'''
    __return_type__ = sqltypes.Integer    
    def __init__(self, db_id, lstart, unreservedpgs, **kwargs):
        super(curunreservedpgs, self).__init__(self, args=(db_id, lstart, unreservedpgs), **kwargs)

class pagesize(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Integer    
    def __init__(self, object_id, db_id=None, index_id = None, **kwargs):
        super(pagesize, self).__init__(self, args=(object_id, db_id, index_id), **kwargs)

class row_count(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Integer    
    def __init__(self, db_id, object_id, ptnid = None, **kwargs):
        super(curunreservedpgs, self).__init__(self, args=(db_id, object_id, ptnid), **kwargs)

class is_quiesced(sql_functions.GenericFunction):
    '''Indicates whether a database is in quiesce database mode. is_quiesced returns 1 if the database is quiesced and 0 if it is not.'''
    __return_type__ = sqltypes.Integer
    def __init__(self, db_id,  **kwargs):
        super(is_quiesced, self).__init__(self, args=(db_id), **kwargs)

class is_sec_service_on(sql_functions.GenericFunction):
    '''Returns 1 if the security service is active and 0 if it is not.'''
    __return_type__ = sqltypes.Integer
    def __init__(self, security_service_name,  **kwargs):
        super(is_sec_service_on, self).__init__(self, args=(security_service_name), **kwargs)          

class left(sql_functions.GenericFunction):
    __return_type__ = sqltypes.String
    def __init__(self, s, n,  **kwargs):
        super(left, self).__init__(self, args=(s, n), **kwargs)

class right(sql_functions.GenericFunction):
    __return_type__ = sqltypes.String
    def __init__(self, s, n,  **kwargs):
        super(right, self).__init__(self, args=(s, n), **kwargs)                  

class replicate(sql_functions.GenericFunction):
    __return_type__ = sqltypes.String
    def __init__(self, s, n,  **kwargs):
        super(replicate, self).__init__(self, args=(s, n), **kwargs)          

class datalength(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Integer

class dateadd(sql_functions.GenericFunction):
    __return_type__ = SybaseDateTime
    def __init__(self, date_part, n, date, **kwargs):
        super(dateadd, self).__init__(self, args=(date_part, n, date), **kwargs)

class datediff(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Integer
    def __init__(self, date_part, date1, date2, **kwargs):
        super(datediff, self).__init__(self, args=(date_part, date1, date2), **kwargs)

class datename(sql_functions.GenericFunction):
    __return_type__ = sqltypes.String
    def __init__(self, date_part, date, **kwargs):
        super(datename, self).__init__(self, args=(date_part, date), **kwargs)

class difference(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Integer
    def __init__(self, string1, string2, **kwargs):
        super(difference, self).__init__(self, args=(string1, string2), **kwargs)

class soundex(sql_functions.GenericFunction):
    __return_type__ = sqltypes.String

class square(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Float

class sqrt(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Float    

class datepart(sql_functions.GenericFunction):
    __return_type__ = sqltypes.Integer
    def __init__(self, date_part, date, **kwargs):
        super(datepart, self).__init__(self, args=(date_part, date), **kwargs)

class get_appcontext(sql_functions.GenericFunction):
    __return_type__ = sqltypes.String
    def __init__(self, context_name, attribute_name, **kwargs):
        super(get_appcontext, self).__init__(self, args=(context_name, attribute_name), **kwargs)        
        
class SybaseSQLCompiler(compiler.DefaultCompiler):
    # See the following link for full documentation
    # http://infocenter.sybase.com/help/index.jsp?topic=/com.sybase.help.ase_15.0.blocks/html/blocks/blocks139.htm
    extract_map = compiler.DefaultCompiler.extract_map.copy()
    extract_map.update ({
        'doy'          : 'dayofyear',
        'dow'          : 'weekday',
        'milliseconds' : 'millisecond',
        'microseconds' : 'microsecond'
    })        

    functions = compiler.DefaultCompiler.functions.copy()
    # TODO:  add in any TSQL functions we need e.g. col_name, object_name and so on.
    # Not sure yet how to deal with optional parameters
    functions.update (
        {
            sql_functions.current_timestamp        : 'GETDATE()',
            sql_functions.current_date             : 'GETDATE()',
            sql_functions.session_user             : 'SUSER_NAME()',
            'current_database'                     : 'DB_NAME()',
            'current_user'                         : 'USER_NAME()',
            user_name                              : 'USER_NAME%(expr)s',            
            'object_id'                            : lambda x: "OBJECT_ID(%s)" % x,                        
            'length'                               : lambda x: "LEN(%s)" % x,
            index_col                              : 'INDEX_COL%(expr)s',
            index_colorder                         : 'INDEX_COLORDER%(expr)s',            
            radians                                : 'RADIANS%(expr)s',
            power                                  : 'POWER%(expr)s',
            biginttohex                            : 'BIGINTTOHEX%(expr)s',
            inttohex                               : 'INTTOHEX%(expr)s',                        
            acos                                   : 'ACOS%(expr)s',
            rand                                   : 'RAND%(expr)s',
            rtrim                                  : 'RTRIM%(expr)s',
            ltrim                                  : 'LTRIM%(expr)s',            
            asin                                   : 'ASIN%(expr)s',
            atan                                   : 'ATAN%(expr)s',
            atn2                                   : 'ATN2%(expr)s',
            reverse                                : 'REVERSE%(expr)s',            
            cot                                    : 'COT%(expr)s',
            host_name                              : 'HOST_NAME()',
            host_id                                : 'HOST_ID()',            
            sin                                    : 'SIN%(expr)s',
            exp                                    : 'EXP%(expr)s',
            log                                    : 'LOG%(expr)s',
            log10                                  : 'LOG10%(expr)s',
            pi                                     : 'PI()',                        
            sql_functions.char_length              : lambda x: "LEN(%s)" % x,
            }
        )

    def visit_binary(self, binary):
        #XXX: Why is this important?
        """Move bind parameters to the right-hand side of an operator, where possible."""
        if isinstance(binary.left, expression._BindParamClause) and binary.operator == operator.eq:
            return self.process(expression._BinaryExpression(binary.right, binary.left, binary.operator))
        else:
            return super(SybaseSQLCompiler, self).visit_binary(binary)

    def visit_extract(self, extract):
        field = self.extract_map.get(extract.field, extract.field)
        return "DATEPART('%s', %s)" % (field, self.process(extract.expr))

    def label_select_column(self, select, column, asfrom):
        if isinstance(column, expression.Function):
            return column.label(None)
        else:
            return super(SybaseSQLCompiler, self).label_select_column(select, column, asfrom)

# The python-sybase driver uses a @foo naming-scheme for placeholders
# in prepared statement. Note that the ExecutionContext has to be
# modified so that it prepends '@' to the parameters dictionary.

class SybaseSQLCompiler_pythonsybase(SybaseSQLCompiler):
    def bindparam_string(self, name):
        return "@%s" % name

class SybaseSQLSchemaGenerator(compiler.SchemaGenerator):
    def get_column_specification(self, column, **kwargs):

        colspec = self.preparer.format_column(column)

        if (not getattr(column.table, 'has_sequence', False)) and column.primary_key and \
                column.autoincrement and isinstance(column.type, sqltypes.Integer):
            if column.default is None or (isinstance(column.default, schema.Sequence) and column.default.optional):
                column.sequence = schema.Sequence(column.name + '_seq')

        if hasattr(column, 'sequence'):
            column.table.has_sequence = column
            colspec += " INTEGER IDENTITY"
        else:
            colspec += " " + column.type.dialect_impl(self.dialect).get_col_spec()

        default = self.get_column_default_string(column)
        if default is not None:
            colspec += " DEFAULT " + default

        # Columns (most datatypes but not 'bit') may default to 'NOT NULL' so be explicit
        # assumes that SybaseBoolean derives from Boolean
        if not issubclass(Boolean, type(column.type)):
            if column.nullable == 1:
                colspec += " NULL"
            elif column.nullable == 0:
                colspec += " NOT NULL"

        return colspec

class SybaseSQLSchemaDropper(compiler.SchemaDropper):
    import logging
    def visit_index(self, index):
        self.append("\nDROP INDEX %s.%s" % (
            self.preparer.quote_identifier(index.table.name),
            self.preparer.quote(self._validate_identifier(index.name, False), index.quote)
            ))
        self.execute()

    def visit_table(self, table):
        logging.getLogger('sqlalchemy.engine').debug('Hello from visit_table: %s' % (table.name))
        from Sybase import DatabaseError

        for listener in table.ddl_listeners['before-drop']:
            listener('before-drop', table, self.connection)

        for column in table.columns:
            if column.default is not None:
                self.traverse_single(column.default)

        # We need something here that will drop foreign key constraints
        # from any tables that refer to this table

        # s = sql.select(['*'],from_obj=fk_select.join(sysobjects,
        # fk_select.c.FKTABLE_CAT ==
        # sysobjects.c.name)).where(sysobjects.c.name == table.name)
        try:
            self.append("\nDROP TABLE " + self.preparer.format_table(table))
            self.execute()
        except DatabaseError:
            logging.getLogger('sqlalchemy.engine').debug('I got an exception for table %s' % (table.name))

        for listener in table.ddl_listeners['after-drop']:
            listener('after-drop', table, self.connection)



class SybaseSQLDefaultRunner(base.DefaultRunner):
    pass

class SybaseSQLIdentifierPreparer(compiler.IdentifierPreparer):
    reserved_words = set([
    "add",
    "all",
    "alter",
    "and",
    "any",
    "as",
    "asc",
    "backup",
    "begin",
    "between",
    "bigint",
    "binary",
    "bit",
    "bottom",
    "break",
    "by",
    "call",
    "capability",
    "cascade",
    "case",
    "cast",
    "char",
    "char_convert",
    "character",
    "check",
    "checkpoint",
    "close",
    "comment",
    "commit",
    "connect",
    "constraint",
    "contains",
    "continue",
    "convert",
    "create",
    "cross",
    "cube",
    "current",
    "current_timestamp",
    "current_user",
    "cursor",
    "date",
    "dbspace",
    "deallocate",
    "dec",
    "decimal",
    "declare",
    "default",
    "delete",
    "deleting",
    "desc",
    "distinct",
    "do",
    "double",
    "drop",
    "dynamic",
    "else",
    "elseif",
    "encrypted",
    "end",
    "endif",
    "escape",
    "except",
    "exception",
    "exec",
    "execute",
    "existing",
    "exists",
    "externlogin",
    "fetch",
    "first",
    "float",
    "for",
    "force",
    "foreign",
    "forward",
    "from",
    "full",
    "goto",
    "grant",
    "group",
    "having",
    "holdlock",
    "identified",
    "if",
    "in",
    "index",
    "index_lparen",
    "inner",
    "inout",
    "insensitive",
    "insert",
    "inserting",
    "install",
    "instead",
    "int",
    "integer",
    "integrated",
    "intersect",
    "into",
    "iq",
    "is",
    "isolation",
    "join",
    "key",
    "lateral",
    "left",
    "like",
    "lock",
    "login",
    "long",
    "match",
    "membership",
    "message",
    "mode",
    "modify",
    "natural",
    "new",
    "no",
    "noholdlock",
    "not",
    "notify",
    "null",
    "numeric",
    "of",
    "off",
    "on",
    "open",
    "option",
    "options",
    "or",
    "order",
    "others",
    "out",
    "outer",
    "over",
    "passthrough",
    "precision",
    "prepare",
    "primary",
    "print",
    "privileges",
    "proc",
    "procedure",
    "publication",
    "raiserror",
    "readtext",
    "real",
    "reference",
    "references",
    "release",
    "remote",
    "remove",
    "rename",
    "reorganize",
    "resource",
    "restore",
    "restrict",
    "return",
    "revoke",
    "right",
    "rollback",
    "rollup",
    "save",
    "savepoint",
    "scroll",
    "select",
    "sensitive",
    "session",
    "set",
    "setuser",
    "share",
    "smallint",
    "some",
    "sqlcode",
    "sqlstate",
    "start",
    "stop",
    "subtrans",
    "subtransaction",
    "synchronize",
    "syntax_error",
    "table",
    "temporary",
    "then",
    "time",
    "timestamp",
    "tinyint",
    "to",
    "top",
    "tran",
    "trigger",
    "truncate",
    "tsequal",
    "unbounded",
    "union",
    "unique",
    "unknown",
    "unsigned",
    "update",
    "updating",
    "user",
    "using",
    "validate",
    "values",
    "varbinary",
    "varchar",
    "variable",
    "varying",
    "view",
    "wait",
    "waitfor",
    "when",
    "where",
    "while",
    "window",
    "with",
    "work",
    "writetext",
    ])

    # This is much handier than messing around with 'set quoted_identifier' etc.
    def __init__(self, dialect):
        super(SybaseSQLIdentifierPreparer, self).__init__(dialect, initial_quote = '[', final_quote = ']')

    def quote_schema(self, schema, force=True):
        """Prepare a quoted table and schema name."""
        result = '.'.join([self.quote(x, force) for x in schema.split('.')])
        return result        

#XXX: reorder
__all__ = [
    'SybaseBigInteger',
    'SybaseBinary',
    'SybaseBoolean',
    'SybaseChar',
    'SybaseDate',
    'SybaseDateTime',
    'SybaseFloat',
    'SybaseInteger',
    'SybaseMoney',
    'SybaseNumeric',
    'SybaseSmallInteger',
    'SybaseSmallMoney',
    'SybaseString',
    'SybaseText',
    'SybaseTime',
    'SybaseTimeStamp',
    'SybaseTinyInteger',
    'SybaseTypeError'
    'SybaseUniqueIdentifier',
    ]


ischema = MetaData()


# We use the pseudo-table of the first 16 integers to help with
# various reflection functions. See Itzik Ben-Gan's publications for
# some pretty compelling examples of why an auxilliary 'nums' table is
# a good idea.


# need to have the doubly nested derived table as SA does not support
# labels for sql.text() clauses. See thread on sqlalchemy google
# groups entitled: 'How to use a subquery to emulate an auxilliary
# numbers table'

nums = sql.subquery('nums', ['n'], from_obj=sql.text(r"""
          (
              SELECT 1 as n
                           UNION ALL SELECT 2
                           UNION ALL SELECT 3 
                           UNION ALL SELECT 4 
                           UNION ALL SELECT 5
                           UNION ALL SELECT 5
                           UNION ALL SELECT 6
                           UNION ALL SELECT 7
                           UNION ALL SELECT 8
                           UNION ALL SELECT 9
                           UNION ALL SELECT 10
                           UNION ALL SELECT 11
                           UNION ALL SELECT 12
                           UNION ALL SELECT 13
                           UNION ALL SELECT 14
                           UNION ALL SELECT 15
                           UNION ALL SELECT 16
           ) AS foo
"""
                                                     )
                    )

sane = sql.subquery('sane',
                    ['constrid',
                     'n',
                     'fk_column_number',
                     'pk_column_number',
                     ],
                    from_obj=sql.text(r"""
(
SELECT constrid,
              n, 
              CASE WHEN n=1  THEN r.fokey1 
                   WHEN n=2  THEN r.fokey2 
                   WHEN n=3  THEN r.fokey3 
                   WHEN n=4  THEN r.fokey4
                   WHEN n=5  THEN r.fokey5
                   WHEN n=6  THEN r.fokey6
                   WHEN n=7  THEN r.fokey7
                   WHEN n=8  THEN r.fokey8
                   WHEN n=9  THEN r.fokey9
                   WHEN n=10  THEN r.fokey10
                   WHEN n=11  THEN r.fokey11
                   WHEN n=12  THEN r.fokey12
                   WHEN n=13  THEN r.fokey13
                   WHEN n=14  THEN r.fokey14
                   WHEN n=15  THEN r.fokey15
                   WHEN n=16  THEN r.fokey16
              END AS fk_column_number,
              CASE  WHEN n=1 THEN r.refkey1
                    WHEN n=2 THEN r.refkey2
                    WHEN n=3 THEN r.refkey3
                    WHEN n=4 THEN r.refkey4 
                    WHEN n=5 THEN r.refkey5
                    WHEN n=6 THEN r.refkey6
                    WHEN n=7 THEN r.refkey7
                    WHEN n=8 THEN r.refkey8
                    WHEN n=9 THEN r.refkey9
                    WHEN n=10 THEN r.refkey10
                    WHEN n=11 THEN r.refkey11
                    WHEN n=12 THEN r.refkey12
                    WHEN n=13 THEN r.refkey13
                    WHEN n=14 THEN r.refkey14
                    WHEN n=15 THEN r.refkey15
                    WHEN n=16 THEN r.refkey16
              END AS pk_column_number
        FROM sysreferences r, (              SELECT 1 as n
                           UNION ALL SELECT 2
                           UNION ALL SELECT 3 
                           UNION ALL SELECT 4 
                           UNION ALL SELECT 5
                           UNION ALL SELECT 5
                           UNION ALL SELECT 6
                           UNION ALL SELECT 7
                           UNION ALL SELECT 8
                           UNION ALL SELECT 9
                           UNION ALL SELECT 10
                           UNION ALL SELECT 11
                           UNION ALL SELECT 12
                           UNION ALL SELECT 13
                           UNION ALL SELECT 14
                           UNION ALL SELECT 15
                           UNION ALL SELECT 16
                      ) AS nums
       WHERE n < = keycnt -- Not sure if this condition is correct
       AND EXISTS (SELECT *
                     FROM sysconstraints con
                    WHERE r.constrid = con.constrid
                     AND (con.status & 0x40) = 0x40 --  a referential constraint
                  )       
     ) AS bar
     """)
                    )
                    

# These are SchemaItem wrappers on top of some of the Sybase system
# tables that store the catalog information. Per table, the list of
# columns is not at all complete and I have only included stuff that
# is both documented and required to implement the SA introspection
# API.

systypes = Table("systypes", ischema,
                       Column("usertype",    Integer,  primary_key = True),
                       Column("name",        String),
                       Column("type",        Integer),
                       Column("variable",    Boolean),
                       Column("allownulls",  Boolean),
                       Column("prec",        SmallInteger),
                       Column("scale",       SmallInteger),
                       Column("ident",       SmallInteger),
                 )

sysusers = Table("sysusers", ischema,
                       Column("uid",    Integer,  primary_key = True),
                       Column("suid",   Integer,  nullable = False),
                       Column("gid",    Integer,  nullable = False),                                  
                       Column("name",   String,   nullable = False),
                       Column("environ",   String, nullable = True),                 
                 )


sysobjects = Table("sysobjects", ischema,
                   Column("id",         Integer, primary_key=True),
                   Column("uid",        Integer,      nullable=0),                   
                   Column("name",       String,       nullable=0),
                   Column("type",       CHAR(2),      nullable=0),
                   Column("userstat",   SmallInteger, nullable=0),
                   Column("sysstat",    SmallInteger, nullable=0),
                   Column("indexdel",   SmallInteger, nullable=0),
                   Column("schemacnt",  SmallInteger, nullable=0),                                                            
                   Column('crdate',     DateTime,     nullable=0),
                   Column('expdate',    DateTime,     nullable=0),
                   Column("deltrig",    Integer,      nullable=0),
                   Column("instrig",    Integer,      nullable=0),
                   Column("updtrig",    Integer,      nullable=0),
                   Column("ckfirst",    Integer,      nullable=0),
                   Column("loginame",   String,       nullable=1),
                   Column("identburnmax", Numeric,    nullable=1),                                        
                   )

syscolumns = Table("syscolumns", ischema,
                   Column("id",         Integer,      ForeignKey(sysobjects.c.id), primary_key=True),
                   Column("number",     SmallInteger, primary_key=True),
                   Column('colid',      SmallInteger, primary_key=True),
                   Column("status",     SmallInteger, nullable=False),                       
                   Column("type",       SmallInteger, nullable=False),
                   Column("length",     Integer,      nullable=False),
                   Column("offset",     SmallInteger, nullable=False),
                   Column("usertype",   SmallInteger, ForeignKey(systypes.c.usertype), nullable=False),
                   Column("cdefault",   Integer,      nullable=False),
                   Column("domain",     Integer,      nullable=False),
                   Column("length",     Integer,      nullable=False),
                   Column("name",       String,       nullable=False),
                   Column("prec",       SmallInteger, nullable=True),
                   Column("scale",      SmallInteger, nullable=True),
                )

sysconstraints = Table("sysconstraints", ischema,
                       Column("constraintid",         Integer,      ForeignKey(sysobjects.c.id), primary_key=True),
                       Column("tableid",              Integer,      ForeignKey(sysobjects.c.id)),
                       Column("colid",                SmallInteger, nullable=False),
                       Column("status",               Integer,      nullable=False),
                       ForeignKeyConstraint(['tableid',
                                             'colid',
                                             ],
                                            ['syscolumns.id',
                                             'syscolumns.colid',
                                             ]),
                       )

sysreferences = Table("sysreferences", ischema,
                      Column("indexid",         SmallInteger),
                      Column("constrid",        Integer, ForeignKey(sysobjects.c.id)),
                      Column("tableid",         Integer, ForeignKey(sysobjects.c.id)),
                      Column("reftabid",        Integer), # NB: This may be outside this database
                      Column("keycnt",          SmallInteger),
                      Column("status",          SmallInteger),
                      Column("status",          SmallInteger),
                      Column("frgndbid",        SmallInteger),
                      Column("pmrydbid",        SmallInteger),
                      Column("status",          SmallInteger),

                      Column("fokey1",          SmallInteger),
                      Column("fokey2",          SmallInteger),
                      Column("fokey3",          SmallInteger),
                      Column("fokey4",          SmallInteger),
                      Column("fokey5",          SmallInteger),
                      Column("fokey6",          SmallInteger),
                      Column("fokey7",          SmallInteger),
                      Column("fokey8",          SmallInteger),
                      Column("fokey9",          SmallInteger),
                      Column("fokey10",         SmallInteger),
                      Column("fokey11",         SmallInteger),
                      Column("fokey12",         SmallInteger),
                      Column("fokey13",         SmallInteger),
                      Column("fokey14",         SmallInteger),
                      Column("fokey15",         SmallInteger),
                      Column("fokey16",         SmallInteger),

                      Column("refkey1",         SmallInteger),
                      Column("refkey2",         SmallInteger),
                      Column("refkey3",         SmallInteger),
                      Column("refkey4",         SmallInteger),
                      Column("refkey5",         SmallInteger),
                      Column("refkey6",         SmallInteger),
                      Column("refkey7",         SmallInteger),
                      Column("refkey8",         SmallInteger),
                      Column("refkey9",         SmallInteger),
                      Column("refkey10",        SmallInteger),
                      Column("refkey11",        SmallInteger),
                      Column("refkey12",        SmallInteger),
                      Column("refkey13",        SmallInteger),
                      Column("refkey14",        SmallInteger),
                      Column("refkey15",        SmallInteger),
                      Column("refkey16",        SmallInteger),
                      Column("frgndbname",      String(30)),
                      Column("pmrydbname",      String(30)),
                      )

sysindexes = Table("sysindexes", ischema,
                   Column('id',                    Integer,      ForeignKey(sysobjects.c.id), primary_key = True),
                   Column('indid',                 SmallInteger, primary_key = True),                   
                   Column('name',                  String,       nullable = True),
                   Column('status2',               SmallInteger, nullable = False),
                   Column('status',                SmallInteger, nullable = False),
                   Column('maxrowsperpage',        SmallInteger, nullable = False),
                   Column('minlen',                SmallInteger, nullable = False),
                   Column('maxlen',                SmallInteger, nullable = False),
                   Column('maxirow',               SmallInteger, nullable = False),
                   Column('keycnt',                SmallInteger, nullable = False),
                   Column('soid',                  SybaseTinyInteger,  nullable = False),
                   Column('csid',                  SybaseTinyInteger,  nullable = False),
                   Column('fill_factor',           SmallInteger, nullable = True),
                   Column('res_page_gap',          SmallInteger, nullable = True),
                   Column('exp_rowsize',           SmallInteger, nullable = True),
                   Column('identitygap',           Integer,      nullable = True),
                   Column('crdate',                DateTime,     nullable = True),
                   Column('partitiontype',         SmallInteger, nullable = True),
                   Column('conditionid',           Integer,      nullable = True),
                   )



class logging_wrapper(object):
    '''forward python-sybase debug message to Python logging framework'''
    import logging

    my_logger = logging.getLogger('python-sybase') # XXX

    def write(self, msg):
        self.my_logger.debug(msg.strip())
        
    def flush(self):
        pass


# Here are all the various classes for the Sybase types. A lot of
# these are copied verbatim from the ASA driver.

class SybaseTypeError(sqltypes.TypeEngine):
    def result_processor(self, dialect):
        return None

    def bind_processor(self, dialect):
        def process(value):
            raise exc.InvalidRequestError("Data type not supported", [value])
        return process

    def get_col_spec(self):
        raise exc.CompileError("Data type not supported")


class SybaseSQLExecutionContext(default.DefaultExecutionContext):
    logger = logging.getLogger('python-sybase')

    def _table_identity_column(self, t):
        """Return the name of the this table's identity column"""
        # negative caching
        if not hasattr(t, '_identity_column'):
            t._identity_column = None
            s = sql.select([syscolumns.c.name], from_obj=syscolumns.join(sysobjects))
            s = s.where(sql.and_(sysobjects.c.name == t.name, sql.text("(status & 128 = 128)")))
            r = self.connection.execute(s).fetchone()
            if r is not None:
                t._identity_column  = r[0]
        return t._identity_column
    
    def pre_exec(self):
        # These keep state between pre_exec and post_exec
        self.HAS_IDENTITY = False        
        self.IDENTITY_INSERT = False

        # What about UPDATE statements? Is it even possible in Sybase
        # to update an identity column?
        if self.compiled.isinsert:
            t = self.compiled.statement.table
            if self._table_identity_column(t) is not None:
                self.HAS_IDENTITY = True

                identity_column = self._table_identity_column(t)
                # 'identity_column is the *database-level name* of the
                # column. Since the parameters may have different
                # names (this will happen if a named parameter, 'key',
                # was passed to the Column constructor), we need to
                # project out the database-level names of the columns
                # in the parameter list to see if we are inserting to
                # an identity column.

                if identity_column in [t.c[key].name for key in self.compiled_parameters[0] if hasattr(t.c, key)]:
                    self.IDENTITY_INSERT = True
                    self.logger.debug('setting IDENTITY_INSERT ON FOR %s' % (t))
                    
                    # Executing this statement (which does not return
                    # a result set) on self.cursor seems to cause the
                    # underlying connection to be returned to the
                    # connection pool (thus undoing what we are trying
                    # to achieve here). This is consistent with the
                    # documentation but is not what is wanted so we
                    # execute the statement against self.connection
                    # instead.

                    self.connection.execute("SET IDENTITY_INSERT %s ON" % 
                                        self.dialect.identifier_preparer.format_table(self.compiled.statement.table))


    
    def post_exec(self):
        # 
        if self.HAS_IDENTITY:
            # If we were inserting values into the identity column
            # then they will not be available to use via @@IDENTITY
            if self.IDENTITY_INSERT:
                self.logger.debug('clearing IDENTITY_INSERT for %s' %(self.compiled.statement.table))
                self.connection.execute("SET IDENTITY_INSERT %s OFF" % self.dialect.identifier_preparer.format_table(self.compiled.statement.table))
            else:
                lastrowid = self.connection.execute("SELECT @@identity AS lastrowid").fetchone()[0]
                if lastrowid > 0:
                    self._last_inserted_ids = int(lastrowid)




class Sybase_pythonsybaseExecutionContext(SybaseSQLExecutionContext):
    # The python-sybase module only supports named placeholders
    # (i.e. only dictionaries or sequences of dictionaries as
    # parameters: no tuples or sequences of tuples) and enforces the
    # convention that the parameters for the named placeholders have
    # leading '@' characters. Mike Bayer provided this neat solution.

    # New dictionary keys were Unicode and this caused some problems
    # within ct-lib: a type exception occured when trying to name a
    # DataBuf. This is a sufficiently low-level (and unexpected)
    # problem that I pretty sure that similar problem exist elsewhere
    # in the codebase. Sybase has support for Unicode data but it may
    # not be supported for *identifiers*
    
    def pre_exec(self):
        super(Sybase_pythonsybaseExecutionContext, self).pre_exec()                
        self.parameters = [
            dict(('@' + str(key), value) for key, value in p.iteritems()) for p in self.parameters
        ]

class SybaseSQLExecutionContext_pyodbc(SybaseSQLExecutionContext):
    def __init__(self, dialect, connection, compiled=None, statement=None, parameters=None):
        super(SybaseSQLExecutionContext_pyodbc, self).__init__(dialect, connection, compiled, statement, parameters)

class SybaseSQLDialect(default.DefaultDialect):
    import logging
    
    
    has_window_funcs             = False
    max_identifier_length        = 253         # ASE 15
    name                         = 'sybase'
    supports_alter               = True
    supports_default_values      = False       # ASE does not support 'INSERT INTO tablename DEFAULT VALUES'
    supports_sane_multi_rowcount = False
    supports_sane_rowcount       = False
    supports_unicode_statements  = False

    defaultrunner                = SybaseSQLDefaultRunner
    preparer                     = SybaseSQLIdentifierPreparer
    schemadropper                = SybaseSQLSchemaDropper
    schemagenerator              = SybaseSQLSchemaGenerator
    statement_compiler           = SybaseSQLCompiler    

    colspecs = {
        sqltypes.Binary       : SybaseBinary,
        sqltypes.Boolean      : SybaseBoolean,
        sqltypes.CHAR         : SybaseChar,
        sqltypes.Date         : SybaseDate,
        sqltypes.DateTime     : SybaseDateTime,
        sqltypes.FLOAT        : SybaseFloat,
        sqltypes.Float        : SybaseFloat,
        sqltypes.Integer      : SybaseInteger,
        sqltypes.Numeric      : SybaseNumeric,
        sqltypes.SmallInteger : SybaseSmallInteger,
        sqltypes.String       : SybaseString,
        sqltypes.TIMESTAMP    : SybaseTimeStamp,
        sqltypes.Text         : SybaseText,
        sqltypes.Time         : SybaseTime,
    }

    ischema_names = {
        'bigint'            : SybaseBigInteger,
        'binary'            : SybaseBinary, 
        'bit'               : SybaseBoolean,
        'char'              : SybaseChar,
        'date'              : SybaseDate,
        'daten'             : SybaseDate,
        'datetime'          : SybaseDateTime,
        'datetimn'          : SybaseDateTime,                       
        'decimal'           : SybaseNumeric,
        'decimaln'          : SybaseNumeric,
        'double'            : SybaseFloat,
        'extended type'     : SybaseTypeError,        
        'float'             : SybaseFloat,
        'floatn'            : SybaseFloat,
        'image'             : SybaseBinary,
        'int'               : SybaseInteger,
        'integer'           : SybaseInteger,
        'intn'              : SybaseInteger,
        'java serialization' : SybaseTypeError,             
        'java.lang.Object'  : SybaseTypeError,             
        'longsysname'       : SybaseString,    
        'money'             : SybaseMoney,
        'moneyn'            : SybaseMoney,        
        'nchar'             : SybaseUnicodeString,
        'numeric'           : SybaseNumeric,
        'numeric'           : SybaseNumeric,
        'numericn'          : SybaseNumeric,        
        'nvarchar'          : SybaseUnicodeString,                
        'real'              : SybaseFloat,
        'smalldatetime'     : SybaseSmallDateTime,
        'smallint'          : SybaseSmallInteger,
        'smallmoney'        : SybaseSmallMoney,
        'sysname'           : SybaseString,            
        'text'              : SybaseText,
        'time'              : SybaseTime,
        'timen'             : SybaseTime,        
        'timestamp'         : SybaseTimeStamp,
        'tinyint'           : SybaseTinyInteger,
        'ubigint'           : SybaseUnsignedBigInteger,
        'ubigint'           : SybaseUnsignedBigInteger,                
        'uint'              : SybaseUnsignedInteger,
        'uintn'             : SybaseUnsignedInteger,
        'unichar'           : SybaseUnicodeString,
        'uniqueidentifier'  : SybaseUniqueIdentifier,
        'unitext'           : SybaseUnicodeText,
        'univarchar'        : SybaseUnicodeString,                
        'usmallint'         : SybaseUnsignedSmallInteger,
        'varbinary'         : SybaseBinary,                 
        'varchar'           : SybaseString,
    }                                                       

    execution_ctx_cls = SybaseSQLExecutionContext
    
    def __new__(cls, dbapi=None, *args, **kwargs):
        if cls != SybaseSQLDialect:
            return super(SybaseSQLDialect, cls).__new__(cls, *args, **kwargs)
        if dbapi:
            dialect = dialect_mapping.get(dbapi.__name__)
            return dialect(*args, **kwargs)
        else:
            return object.__new__(cls, *args, **kwargs)

    @base.connection_memoize(('dialect', 'default_schema_name'))
    def get_default_schema_name(self, connection):
        return connection.scalar("SELECT user_name() as user_name")

    @base.connection_memoize(('dialect', 'server_version_info'))
    def server_version_info(self, connection):
        """Convert a pyodbc SQL_DBMS_VER string into a tuple."""
        version = []
        #  A string like this:
        # 'Adaptive Server Enterprise/15.0.2/EBF 15686 ESD#5/P/Solaris AMD64/OS 5.10/ase1502/2528/64-bit/FBO/Tue Jun 17 19:27:04 2008'
        raw_version = connection.scalar('SELECT @@version').split('/')
        version = raw_version[1].split('.') # 15.0.2
        return tuple(version)                

    @classmethod
    def dbapi(cls, module_name=None):
        if module_name:
            try:
                dialect_cls = dialect_mapping[module_name]
                return dialect_cls.import_dbapi()
            except KeyError:
                raise exc.InvalidRequestError("Unsupported SybaseSQL module '%s' requested (must be " + " or ".join([x for x in dialect_mapping.keys()]) + ")" % module_name)
        else:
            for dialect_cls in dialect_mapping.values():
                try:
                    return dialect_cls.import_dbapi()
                except ImportError, e:
                    pass
            else:
                raise ImportError('No DBAPI module detected for SybaseSQL - please install one of ' + " or ".join([x for x in dialect_mapping.keys()]))

    def type_descriptor(self, typeobj):
        newobj = sqltypes.adapt_type(typeobj, self.colspecs)
        return newobj

    def do_begin(self, connection):
        connection.begin()

    def do_rollback(self, connection):
        connection.rollback()

    def last_inserted_ids(self):
        return self.context.last_inserted_ids

    # use the alchemy wrappers on top of the various system table.s
    def table_names(self, connection, schema):
        if schema is None:
            schema = self.default_schema_name

        s = sql.select([sysobjects.c.name],
                       sql.and_(sql.not_(sysobjects.c.name.like("sys%")),
                                sysobjects.c.type == 'U')
                       )
        return [row[0] for row in connection.execute(s).fetchall()]  

    def has_table(self, connection, tablename, schema=None):
        if schema is None:
            schema = self.get_default_schema_name(connection)
        # XXX: need to fix this so that it deals with multi-part
        # identifiers e.g. where the table is in the form
        # mydb.myschema.foo or, perhaps more idiomatically, mydb..foo
        
        s = sql.select([sysobjects.c.name]).where(sysobjects.c.name==tablename).where(sysobjects.c.type=='U')
        s = s.where(sql.func.user_name(sysobjects.c.uid) == schema)
        return bool(connection.scalar(s))

    def reflecttable(self, connection, table, include_columns):

        if table.schema is not None:
            current_schema = table.schema
        else:
            current_schema = self.get_default_schema_name(connection)

        # Refer to the Sybase documentation for interpretation of the
        # various status bits in the system catalog tables. Normally
        # I would recommend using the catalog stored procedures but
        # they have a number of problems:
        # 1) not composable
        # 2) one-by-one API (addmitedly, reflectable is also one table at a time)
        # 3) creates temp tables
        # 4) some may use transactions

        # In this case, I simply could not figure out how to get
        # sp_helpconstraint, sp_fkeys and friends to give me what I
        # wanted.

        if not self.has_table(connection, table.name, current_schema):
            raise exc.NoSuchTableError(table.name)

        # this query returns the columns in the table in the correct
        # order        

        s = sql.select([syscolumns.c.name.label('column_name'),
                        syscolumns.c.status, syscolumns.c.length,
                        syscolumns.c.prec.label('precision'), syscolumns.c.scale,
                        syscolumns.c.colid.label('ordinal_position'),
                        systypes.c.name.label('column_type')
                        ],
                       from_obj = [syscolumns.join(systypes)]
                       ).where(syscolumns.c.id == sql.func.object_id(table.name)).order_by(syscolumns.c.colid)

        for r in connection.execute(s).fetchall():
            (column_name, column_type, is_nullable, is_identity,  ordinal_position) = (
                r.column_name,
                r.column_type,
                r.status & 0x08 == 0x08, # FIXME: define these bitmasks as constants
                r.status & 0x80 == 0x80, # FIXME
                r.ordinal_position
                )
             
            if include_columns and column_name not in include_columns:
                continue

            sa_column_type = self.ischema_names[column_type]

            # we pack the argument into a dictionary and use apply()
            # to generate the SA type

            args = {}

            if (r.length
                   and (r.column_type.find('timestamp') == -1)
                   and not issubclass(SybaseNumeric, sa_column_type)
                   and r.column_type.find('text') == -1):
                args['length'] = r.length

            if r.scale:
                args['scale'] = r.scale

            if r.precision:
                args['precision'] = r.precision
                
            c = schema.Column(column_name,
                              apply(sa_column_type, (), args),
                              nullable      = is_nullable,
                              autoincrement = is_identity,
                              )

            # the ischema_names dict should be complete but if it
            # isn't then the code will bomb out with an exception.

            table.append_column(c)

        # Now let's try and find a PK by introspecting over the
        # indexes on this table (in Sybase, a PK constraint is
        # implemented as a unique index with:
        #     status & 0x800 == 0x800
        # )

        # It may be the case that some of the tables we are interested
        # in do not have PK constraints but instead have unique
        # indexes on non-nullable columns. If so, any of them can
        # serve as a primary key.
        
        s = sql.select([sysindexes.c.name.label('index_name'),
                        sysindexes.c.id,
                        sysindexes.c.indid,
                        sysobjects.c.name.label('table_name'),
                        sysindexes.c.status,
                        sql.func.index_col(sql.func.object_name(sysindexes.c.id),
                                           sysindexes.c.indid,
                                           nums.c.n,
                                           sysobjects.c.uid
                                           ).label('column_name'),
                        nums.c.n.label('column_ordinal'),
                        sysobjects.c.uid
                        ],
                       from_obj=[sysindexes.join(nums,
                                                 sql.text('n <= keycnt')
                                                 ).join(sysobjects)
                                 ]
                       ).where(sysobjects.c.name == table.name).order_by('table_name', 'index_name', nums.c.n)


        PK = {}
        INDEXES = {}
        for r in connection.execute(s).fetchall():
            (index_name, column_name, column_ordinal) = (
                r.index_name,
                r.column_name,
                r.column_ordinal,
                )

            # index_col() can return NULL in some cases ... presumably
            # something to do the different interpretation of keycnt
            # depending on whether the index is clustered or not.
            
            if column_name is None:
                continue

            # I think we have to raise some kind of exception here if
            # we try and reflect on an index when the column is
            # omitted from include_columns?  Alternatively, we can
            # skip over any index or constraint that contains a column
            # which is not in 'include_columns' i.e.  'not exists
            # column where column not in include_columns' or,
            # expressed in more positive tones, 'constraints where all
            # columns in the constraint are in include_columns'

            if include_columns and column_name not in include_columns:
                continue

#                 raise exc.NoSuchColumnError(
#                     "Could not create PrimaryKey/Index '%s' on table '%s': "
#                     "table '%s' has column named '%s' but it is not present in include_columns:%s" % (
#                     index_name, table.name, table.name, column_name,','.join(include_columns)))


            # table.primary_key.add(table.c[row[0]])                

            if r.status & 0x800 == 0x800:
                if not index_name in PK.keys():
                    PK[index_name] = PrimaryKeyConstraint(name = index_name)
                PK[index_name].add(table.c[column_name])                    
            else:
                if not index_name in INDEXES.keys():
                    INDEXES[index_name] =  Index(index_name, unique=(r.status & 0x2 == 0x2))
                INDEXES[index_name].append_column(table.c[column_name])

        # There will be at most one PK. There is no need to iterate
        # over the INDEXES collection as each index is bound to the
        # correct table by virtue of column *objects* being used to
        # construct the Index SchemaItem (and columns already have a
        # reference to their table)

        for primary_key in PK.values():
            table.append_constraint(primary_key)

        FK ={}
        # We should use the objectid of our table in the query rather
        # than mucking around with table.name == sql.func.object_name. 
        #
        # This code does *NOT* work for fully-qualified table names.

        unpivot = sql.select([sane.c.constrid,
                              sql.func.db_name(sysreferences.c.pmrydbid).label('PKTABLE_CAT'),
                              sql.func.object_name(sysreferences.c.reftabid,
                                                   sysreferences.c.pmrydbid).label('PKTABLE_NAME'),
                              sql.func.col_name(sysreferences.c.reftabid,
                                                   sane.c.pk_column_number,
                                                   sysreferences.c.pmrydbid).label('PKCOLUMN_NAME'),
                              sql.func.db_name(sysreferences.c.frgndbid).label('FKTABLE_CAT'),
                              sql.func.user_name(sysobjects.c.uid).label('FKTABLE_SCHEM'),
                              sql.func.object_name(sysreferences.c.tableid,
                                                   sysreferences.c.frgndbid).label('FKTABLE_NAME'),
                              sql.func.col_name(sysreferences.c.tableid,
                                                   sane.c.fk_column_number,
                                                   sysreferences.c.frgndbid).label('FKCOLUMN_NAME'),
                              sql.func.object_name(sysreferences.c.constrid).label('FK_NAME'),
                              sane.c.n,
                              sane.c.fk_column_number,
                              sane.c.pk_column_number,
                              ],
                             from_obj=sysreferences.join(sane,
                                                         sane.c.constrid == sysreferences.c.constrid
                                                         ).join(sysobjects,
                                                                sysreferences.c.tableid == sysobjects.c.id)
                             ).where(table.name == sql.func.object_name(sysreferences.c.tableid, sysreferences.c.frgndbid)).order_by(sane.c.constrid, sane.c.n)

        for row in connection.execute(unpivot).fetchall():
            if (row.FKTABLE_CAT == row.PKTABLE_CAT):
                if (not table.schema):
                    #XXX: This is totally wrong: it assumes the PK
                    #table is in the same schema.
                    schema.Table(row.PKTABLE_NAME,
                                 table.metadata,
                                 autoload=True,
                                 autoload_with=connection)                            
                    pkcn = '%s.%s' % (row.PKTABLE_NAME, row.PKCOLUMN_NAME)
                else:
                    schema.Table(row.PKTABLE_NAME,
                                 table.metadata,
                                 schema = current_schema,
                                 autoload=True,
                                 autoload_with=connection)                    
                    pkcn = '%s.%s.%s' % (current_schema, row.PKTABLE_NAME, row.PKCOLUMN_NAME)                    
            else:
                #XXX: this too is also totally wrong: it assumes that the PK table is in the 'dbo' schema
                # This should be fixed by selecting out the owner:
                #
                #    SELECT USER_NAME(sysobjects.uid) AS rschema
                #      FROM PKTABLE_CAT.dbo.sysobjects
                #     WHERE id = sysreferences.reftabid
                #
                # It is unfortunate that Sybase does not (to the best
                # of my knowledge) provide an 'object_owner' function.

                # this won't work as we don't yet support reflecting
                # on objects in a different database.
                
                schema.Table(row.PKTABLE_NAME,
                             table.metadata,
                             schema='.'.join(row.PKTABLE_CAT, 'dbo'),
                             autoload=True,
                             autoload_with=connection)                            

                pkcn = '%s.dbo.%s.%s' % (row.PKTABLE_CAT, row.PKTABLE_NAME, row.PKCOLUMN_NAME)

            fkcn = row.FKCOLUMN_NAME
            if include_columns and fkcn not in include_columns:
                continue            

            logging.getLogger('sqlalchemy.engine').debug('FKT=%s PKT=%s %s %s' %(row.FKTABLE_NAME, row.PKTABLE_NAME, fkcn, pkcn))
            if not row.FK_NAME in FK.keys():
                FK[row.FK_NAME] = [[fkcn], [pkcn]]
            else:
                FK[row.FK_NAME][0].append(fkcn)
                FK[row.FK_NAME][1].append(pkcn)

        for fk_name in FK.keys():
            logging.getLogger('sqlalchemy.engine').debug('adding  %s %s %s' % (FK[fk_name][0], FK[fk_name][1], fk_name))
            f = ForeignKeyConstraint(FK[fk_name][0], FK[fk_name][1], name = fk_name, link_to_name = True)
            logging.getLogger('sqlalchemy.engine').debug("adding constraint %s" %(repr(f)))
            table.append_constraint(f)


# XXX: How do we move this into the SybaseSQLDialect_pythonsybase
# class and have it work as an instance method?

def hacked_execute(self, sql, params=None):
    '''DB-API Cursor.execute() hacked to work with tuples
    '''
    from Sybase import _ctx,_FetchLazy,DataBuf,DataBufType
    from sybasect import CS_LANG_CMD,CS_SUCCEED
    import sys
    _ctx.debug_msg('Cursor.execute (%s, %s,%s)\n' %(type(self), sql, repr(params)))
    if self._closed:
        raise ProgrammingError('cursor is closed')
    self._lock()
    try:
        # Discard any previous results
        self._fetcher = None

        # Prepare to retrieve new results.
        fetcher = self._fetcher = _FetchLazy(self._owner)
        cmd = fetcher._cmd
        cmd.ct_command(CS_LANG_CMD, sql)

        _ctx.debug_msg('parameters have type  %s' %(type(params)))
        _ctx.debug_msg('parameters = %s' %(repr(params)))
        if type(params) is type({}):
            for name, value in params.items():
                _ctx.debug_msg('name,value,type=%s,%s,%s' %(name,value, type(value)))
                buf = DataBuf(value)
                _ctx.debug_msg('buf=%s' %(repr(buf)))
                _ctx.debug_msg('dir(buf)=%s' %(repr(dir(buf))))                                
                buf.name = name
                status = cmd.ct_param(buf)

                if status != CS_SUCCEED:
                    fetcher._raise_error(Error, 'ct_param')
        else:
            for value in params:
                if isinstance(value, DataBufType):
                    buf = value
                else:
                    buf = DataBuf(value)
                status = cmd.ct_param(buf)
                if status != CS_SUCCEED:
                    fetcher._raise_error(Error, 'ct_param')

        self.description = fetcher.start(self.arraysize)
        self.rowcount = fetcher.rowcount
    finally:
        self._unlock()


class SybaseSQLDialect_pythonsybase(SybaseSQLDialect):
    execution_ctx_cls     = Sybase_pythonsybaseExecutionContext
    statement_compiler    = SybaseSQLCompiler_pythonsybase


        
    @classmethod
    def import_dbapi(cls):
        import Sybase
        import sybasect
        import sqlalchemy
        Sybase.set_debug(logging_wrapper())
        Sybase._ctx.debug=1

        def server_message_callback(ctx, conn, msg):
            logging.getLogger('sqlalchemy.engine').debug('got server callback  %s from Sybase' % Sybase._fmt_server(msg))

        def client_message_callback(ctx, conn, msg):
            logging.getLogger('sqlalchemy.engine').debug('got client callback %s from Sybase' % Sybase._fmt_client(msg))                    

        Sybase._ctx.ct_callback(sybasect.CS_SET, sybasect.CS_SERVERMSG_CB, server_message_callback)
        Sybase._ctx.ct_callback(sybasect.CS_SET, sybasect.CS_CLIENTMSG_CB, client_message_callback)        
        Sybase.Cursor.execute = hacked_execute
        #return sqlalchemy.pool.manage(Sybase, poolclass=sqlalchemy.pool.StaticPool)
        return Sybase

    def create_connect_args(self, url):
        kw = {}
        kw['datetime'] = 'python'        # Stop the annoying diagnostics from the module               
        if url.database:
            kw['database'] = url.database
        if hasattr(url, 'auto_commit'):
            kw['auto_commit'] = url.auto_commit
        if hasattr(url, 'bulkcopy'):
            kw['bulkcopy'] = url.bulkcopy
        if hasattr(url, 'delay_connect'):
            kw['delay_connect'] = url.delay_connect

        kw.update(url.query)

        return [url.host, url.username, url.password], kw

    def is_disconnect(self, e):
        return False

class SybaseSQLDialect_pyodbc(SybaseSQLDialect):
    import sqlalchemy
    execution_ctx_cls     = SybaseSQLExecutionContext_pyodbc
    statement_compiler    = SybaseSQLCompiler
    
    def __init__(self, **params):
        super(SybaseSQLDialect_pyodbc, self).__init__(**params)

    def import_dbapi(cls):
        import sqlalchemy
        import pyodbc as dbapi_module
        return dbapi_module

    import_dbapi = classmethod(import_dbapi)

    def is_disconnect(self, e):
        #XXX: FIXME
        return False

    def do_execute(self, cursor, statement, parameters, context=None, **kwargs):
        super(SybaseSQLDialect_pyodbc, self).do_execute(cursor, statement, parameters, context=context, **kwargs)


    def create_connect_args(self, url):
        '''Return a tuple of *args,**kwargs'''
        # FIXME: handle pyodbc proprietary args
        opts = url.translate_connect_args(username='user')
        opts.update(url.query)

        self.autocommit = False
        if 'autocommit' in opts:
            self.autocommit = bool(int(opts.pop('autocommit')))

        argsDict = {}
        argsDict['UID'] = opts['user']
        argsDict['PWD'] = opts['password']
        argsDict['DSN'] = opts['dsn']

        return [';'.join(["%s=%s"%(key, argsDict[key]) for key in argsDict])], {'autocommit' : self.autocommit}

dialect_mapping = {
    'Sybase'                      : SybaseSQLDialect_pythonsybase,
#    'pyodbc'                      : SybaseSQLDialect_pyodbc    
    }

dialect                    = SybaseSQLDialect
