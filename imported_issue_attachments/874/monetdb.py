# monetdb.py
# Copyright (C) 2007 Matt Harrison matthewharrison AT gmail.com
#
# This module maybe part of SQLAlchemy and is released under
# the MIT License: http://www.opensource.org/licenses/mit-license.php
"""
Todo/issues:
  * Autogeneration of primary keys doesn't work!
  * limit/offset - Need to get working with order by
    Offset not working, but supposed to be in monetdb
  * Need to quote all identifiers, monetdb is picky about
    uppercase
  * dbapi missing BINARY
  * unicode
  * last_inserted_ids doesn't work for subselected params -
    Not currently supported at the cursor level
  * IN statement -
    select ... where name NOT IN ('matt', 'fred')
    will return null name
  * constraints don't support > operators
  
"""
import datetime

import warnings
from sqlalchemy import util, schema, exceptions, pool
from sqlalchemy import types as sqltypes
from sqlalchemy.engine import default, base
from sqlalchemy.sql import compiler
from sqlalchemy.sql import operators as sql_operators

# monetdb types doc
# http://monetdb.cwi.nl/projects/monetdb/SQL/Documentation/Data-Types.html
class MDBNumeric(sqltypes.Numeric):
    def get_col_spec(self):
        if self.precision is None:
            return "NUMERIC"
        else:
            return "NUMERIC(%(precision)s, %(length)s)" \
                   % { 'precision': self.precision,
                       'length' : self.length }


class MDBDecimal(MDBNumeric):
    def get_col_spec(self):
        if self.precision is None or self.length is None:
            return "DECIMAL"
        else:
            return "DECIMAL(%(precision)s, %(length)s)" \
                   % { 'precision': self.precision,
                       'length' : self.length }


class MDBDouble(MDBNumeric):
    def get_col_spec(self):
        return "DOUBLE"


class MDBReal(MDBNumeric):
    def get_col_spec(self):
        return "REAL"


class MDBFloat(MDBNumeric):
    def get_col_spec(self):
        if self.precision is None:
            return "FLOAT"
        else:
            return "FLOAT(%(precision)s)" % { 'precision': self.precision }

        
class MDBInteger(sqltypes.Integer):
    def get_col_spec(self):
        return "INTEGER"


class MDBBigInteger(MDBInteger):
    def get_col_spec(self):
        return "BIGINT"


class MDBSmallInteger(sqltypes.Integer):
    def get_col_spec(self):
        return "SMALLINT"


class MDBDateTime(sqltypes.DateTime):
    def get_col_spec(self):
        return "TIMESTAMP"

    def bind_processor(self, dialect):
        def process(value):
            if value is not None:
                #if datetime.date instance convert to string
                # seems hacky, probably a "correct" way to do this
                # perhaps a monetdb issue 
                if isinstance(value, datetime.date):
                    return str(value) + " 0:00:00"
                return str(value)
            else:
                return None
        return process

    def result_processor(self, dialect):
        def process(value):
            """value is type MonetSQLdb.times.TimeStamp"""
            if value is not None:
                return datetime.datetime(year=value.year, month=value.month, 
                                         day=value.day, hour=value.hour,
                                         minute=value.minute,
                                         second=value.second)
            else:
                return None
        return process


class MDBDate(sqltypes.Date):
    def get_col_spec(self):
        return "DATE"
    
    def bind_processor(self, dialect):
        def process(value):
            if value is not None:
                return str(value)
            else:
                return None
        return process

    def result_processor(self, dialect):
        def process(value):
            """value is type MonetSQLdb.times.Date"""
            if value is not None:
                dvalue = datetime.date(year=value.year, month=value.month,  
                                       day=value.day)
                return dvalue 
            else:
                return None
        return process


class MDBTime(sqltypes.Time):
    def get_col_spec(self):
        return "TIME"
        
    def bind_processor(self, dialect):
        def process(value):
            if value is not None:
                return str(value)
            else:
                return None
        return process

    def result_processor(self, dialect):
        def process(value):
            """value is type MonetSQLdb.times.Time"""
            if value is not None:
                return datetime.time(hour=value.hour, minute=value.minute,
                                     second=value.second)
            else:
                return None
        return process


class MDBText(sqltypes.TEXT):
    def get_col_spec(self):
        return "CLOB"


class MDBString(sqltypes.String):
    def get_col_spec(self):
        return "VARCHAR(%(length)s)" % {'length' : self.length}


class MDBChar(sqltypes.CHAR):
    def get_col_spec(self):
        return "CHAR(%(length)s)" % {'length' : self.length}


class MDBBinary(sqltypes.Binary):
    def get_col_spec(self):
        return "BLOB"

    def bind_processor(self, dialect):
        def process(value):
            return value
        return process


class MDBBoolean(sqltypes.Boolean):
    def get_col_spec(self):
        return "BOOLEAN"
  

COLUMN_SPECS = {
    sqltypes.Integer : MDBInteger,
    sqltypes.SmallInteger : MDBSmallInteger,
    sqltypes.Numeric : MDBNumeric,
    sqltypes.Float : MDBFloat,
    sqltypes.DateTime : MDBDateTime,
    sqltypes.Date : MDBDate,
    sqltypes.Time : MDBTime,
    sqltypes.String : MDBString,
    sqltypes.Binary : MDBBinary,
    sqltypes.Boolean : MDBBoolean,
    sqltypes.TEXT : MDBText,
    sqltypes.CHAR: MDBChar
}

#map monetdb "type" from _columns table to real type
PRAGMA_NAMES = {
    'bigint' : MDBBigInteger,
    'int' : MDBInteger,
    'smallint' : MDBSmallInteger,
    'varchar' : MDBString,
    'char' : MDBChar,
    'text' : MDBText,
    'clob' : MDBText,
    'numeric' : MDBNumeric,
    'decimal' : MDBDecimal,
    'double' : MDBDouble,
    'real' : MDBReal,
    'float' : MDBNumeric,
    'timestamp' : MDBDateTime,
    'datetime' : MDBDateTime,
    'date' : MDBDate,
    'blob' : MDBBinary,
    'boolean': MDBBoolean
}


def descriptor():
    return {'name':'monetdb',
    'description':'MonetDB',
    'arguments':[
        ('host', 'Host Server Name', None),
        ('user', 'Username', None),
        ('password', 'Password', None),
        ('lang', 'Interface language', 'sql')
    ]}

class MDBExecutionContext(default.DefaultExecutionContext):
    pass


class MDBDialect(default.DefaultDialect):
    preexecute_pk_sequences = True
    supports_pk_autoincrement = False #setting to False for prefetch...
    
    def __init__(self, **kwargs):
        default.DefaultDialect.__init__(self, **kwargs)
        
    def dbapi(cls):
        import MonetSQLdb
        return MonetSQLdb
    dbapi = classmethod(dbapi)

    def create_connect_args(self, url):
        opts = url.translate_connect_args()
        return ([], opts)

    def create_execution_context(self, *args, **kwargs):
        return MDBExecutionContext(self, *args, **kwargs)

    def type_descriptor(self, typeobj):
        return sqltypes.adapt_type(typeobj, COLUMN_SPECS)

    def table_names(self, connection, schema):
        s = "SELECT name FROM tables WHERE system=false"
        return [row[0] for row in connection.execute(s)]

    def has_table(self, connection, table_name, schema=None):
        #monetSQLdb converters.py should take care of escaping quotes
        s = "SELECT name FROM tables WHERE system=false AND name=%(name)s"
        c = connection.execute(s, dict(name=table_name.encode(self.encoding)))
        
        row = c.fetchone()
        if row is None:
            return False
        if row[0] > 0:
            return True
        else:
            return False

    def has_sequence(self, connection, sequence_name):
        cursor = connection.execute('''SELECT * FROM sequences
WHERE "name"=%(name)s
''', dict(name=sequence_name.encode(self.encoding)))
        result = bool(not not cursor.rowcount)
        return result
    
    def reflecttable(self, connection, table, include_columns):
        """
        fill in "table" with appropriate items
        """

        #get monetdb id of table
        id_query = """
SELECT id
FROM tables
WHERE system=false AND name=%(name)s"""

        c = connection.execute(id_query,
                               dict(name=table.name))

        row = c.fetchone()
        if row is None:
            raise exceptions.NoSuchTableError(table.name)
        
        table_id = row[0]

        #get primary key fields
        pkey_query = """
SELECT *
FROM keycolumns, keys
WHERE keycolumns.id=keys.id AND
      keys.table_id=%(table_id)s"""
        c = connection.execute(pkey_query, dict(table_id=table_id))

        pkeys = {}
        while True:
            row = c.fetchone()
            if row is None:
                break
            pkey = row[1]
            pkeys[pkey] = pkey

        #get all fields
        field_query = """
SELECT *
FROM _columns
WHERE _columns.table_id=%(table_id)s"""
        c = connection.execute(field_query, dict(table_id=table_id))
        while True:
            row = c.fetchone()
            if row is None:
                break
            name = row[1]
            args = [name]
            col_type = PRAGMA_NAMES.get(row[2], None)
            if col_type is None:
                warnings.warn(RuntimeWarning("Did not recognize type '%s' of column '%s', setting to nulltype" % (row[2], name)))
                col_type = sqltypes.NULLTYPE
            args.append(col_type)

            kw = {}
            kw['primary_key'] = name in pkeys
            kw['nullable'] = row[7] == "true"
            column = schema.Column(*args, **kw)
            table.append_column(column)

        #foreign keys
        fkey_query = """
select
    "pkschema"."name" as "PKTABLE_SCHEMA",
    "pktable"."name" as "PKTABLE_NAME",
    "pkkeycol"."column" as "PKCOLUMN_NAME",
    "pktable"."id" as "PKTABLE_ID",
    "fkschema"."name" as "FKTABLE_SCHEMA",
    "fktable"."name" as "FKTABLE_NAME",
    "fkkeycol"."column" as "FKCOLUMN_NAME",
    "fktable"."id" as "FKTABLE_ID",
    "pkkeycol"."nr" as "KEY SEQ"
from
    "sys"."keys" as "fkkey",
    "sys"."keys" as "pkkey",
    "sys"."keycolumns" as "fkkeycol",
    "sys"."keycolumns" as "pkkeycol",
    "sys"."tables" as "fktable",
    "sys"."tables" as "pktable",
    "sys"."schemas" as "fkschema",
    "sys"."schemas" as "pkschema"
where
    "fktable"."id" = "fkkey"."table_id" and
    "pktable"."id" = "pkkey"."table_id" and
    "fkkey"."id" = "fkkeycol"."id" and
    "pkkey"."id" = "pkkeycol"."id" and
    "fkschema"."id" = "fktable"."schema_id" and
    "pkschema"."id" = "pktable"."schema_id" and
    "fkkey"."rkey" > -1 and
    "fkkey"."rkey" = "pkkey"."id" and
    "fkkeycol"."nr" = "pkkeycol"."nr" and
    "fktable"."id" = %(table_id)s
        """
        constrained = []
        referred = []
        c = connection.execute(fkey_query, dict(table_id=table_id))
        while True:
            row = c.fetchone()
            if row is None:
                break

            fkschema = row[4]
            fktable = row[5]
            fkcol = row[6]
            constrained_column = fkcol

            #column it refers to
            pkschema = row[0]
            pktable = row[1]
            pkcol = row[2]
            referred_column = ".".join([pktable, pkcol])

            constrained.append(constrained_column)
            referred.append(referred_column)

        if constrained:
            table.append_constraint(schema.ForeignKeyConstraint(constrained, referred))

    def do_commit(self, connection):
        """
        appears that commit from command line returns the following
        error, that isn't passed through to python

        >commit;
        !COMMIT: not allowed in auto commit mode

        so disable autocommit
        """
        connection.connection._mapi.setAutocommit(False)
        connection.commit()

    def do_rollback(self, connection):
        """
        seems to have similar issues to commit, so just skip
        """
        connection.rollback()
    
class MDBCompiler(compiler.DefaultCompiler):
    #from mysql to support modulo
    operators = compiler.DefaultCompiler.operators.copy()
    operators.update({
        sql_operators.mod: '%%'
    })

    def visit_function(self, func, result_map=None, **kw):
        """need to support
        SELECT current_date
        type conversion
        inspired by maxdb
        """
        name2type = {"CURRENT_DATE": MDBDate}
        if func.name.upper() in name2type:
            convert_type = name2type[func.name.upper()]
            tup =  (func.name, None, convert_type())
            if result_map is None:
                result_map = {}
            result_map[func.name] = tup
        elif func.name.upper() == "TIMESTAMP":
            #TIMESTAMP doesn't want parens!
            text = "%s %s" %(func.name, self.process(func.clauses))
            return text
        return super(MDBCompiler, self).visit_function(func, **kw)

    def visit_sequence(self, seq):
        """
        from postgres
        when visiting a non PK sequence

        Mandatory so always run
        """
        #need to wrap with parens
        exc = "(select next value for %s)" \
              % self.dialect.identifier_preparer.format_sequence(seq)
        return exc


    def limit_clause(self, select):
        """
        Doesn't work with GROUP BY...
        """
        text = ""
        if select._limit is not None:
            text +=  " \n LIMIT " + str(select._limit)
        if select._offset is not None:
            text += " OFFSET " + str(select._offset)
        return text


class MDBSchemaGenerator(compiler.SchemaGenerator):
    def get_column_specification(self, column, **kwargs):
        colspec = self.preparer.format_column(column)
        colspec += " " + column.type.dialect_impl(self.dialect).get_col_spec()

        col_default = self.get_column_default_string(column)
        if col_default is not None:
            colspec += " DEFAULT " + col_default

        if not column.nullable or column.primary_key:
            colspec += " NOT NULL"

        return colspec

    def visit_sequence(self, sequence):
        if not self.checkfirst  or not self.dialect.has_sequence(self.connection, self.preparer.format_sequence(sequence)):
            self.append("CREATE SEQUENCE %s AS INTEGER" % self.preparer.format_sequence(sequence))
            self.execute()

def col_is_autoinc(column, debug=False):
    pk = column.primary_key
    ai = column.autoincrement
    isin = isinstance(column.type, sqltypes.Integer)
    default = column.default is None or \
              isinstance(column.default, schema.Sequence)
    isinc = pk and ai and isin and default
    
    if debug:
        print "COL", column
        print "pk", pk
        print "ai", ai, "coltype", column.type
        print "isins", isin
        print "default", default, column.default
        print "ISINC bool", isinc        

    return isinc


class MDBSchemaDropper(compiler.SchemaDropper):
    def visit_sequence(self, sequence):
        if not self.checkfirst or self.dialect.has_sequence(self.connection, sequence.name):
            self.append("DROP SEQUENCE %s" % self.preparer.format_sequence(sequence))
            self.execute()


def use_sequence(column):
    """logic from postgres"""
    return (isinstance(column.type, sqltypes.Integer) and column.autoincrement) and (column.default is None or (isinstance(column.default, schema.Sequence) and column.default.optional))

class MDBDefaultRunner(base.DefaultRunner):
    def get_column_default(self, column, isinsert=True):
        """from postgres"""
        if column.primary_key:
            # pre-execute passive defaults on primary keys
            if isinstance(column.default, schema.PassiveDefault):
                return self.execute_string("select %s" % column.default.arg)
            elif isinstance(column.type, sqltypes.Integer) and isinstance(column.default, schema.Sequence):
            #elif use_sequence(column):
                exc = "select next value for %s" \
                      % self.dialect.identifier_preparer.format_sequence(column.sequence)
                next_value = self.execute_string(exc.encode(self.dialect.encoding))
                return next_value
        default_value = super(MDBDefaultRunner, self).get_column_default(column)
        return default_value

    def visit_sequence(self, seq):
        """based on74 postgres
        Always excecute sequences
        """
        exc = "select next value for %s" \
              % self.dialect.identifier_preparer.format_sequence(seq)
        result = self.execute_string(exc)
        return result
        

#borrowed from firebird, update appropriately
RESERVED_WORDS = util.Set(
    ["action", "active", "add", "admin", "after", "all", "alter", "and", "any",
     "as", "asc", "ascending", "at", "auto", "autoddl", "avg", "based", "basename",
     "base_name", "before", "begin", "between", "bigint", "blob", "blobedit", "buffer",
     "by", "cache", "cascade", "case", "cast", "char", "character", "character_length",
     "char_length", "check", "check_point_len", "check_point_length", "close", "collate",
     "collation", "column", "commit", "committed", "compiletime", "computed", "conditional",
     "connect", "constraint", "containing", "continue", "count", "create", "cstring",
     "current", "current_connection", "current_date", "current_role", "current_time",
     "current_timestamp", "current_transaction", "current_user", "cursor", "database",
     "date", "day", "db_key", "debug", "dec", "decimal", "declare", "default", "delete",
     "desc", "descending", "describe", "descriptor", "disconnect", "display", "distinct",
     "do", "domain", "double", "drop", "echo", "edit", "else", "end", "entry_point",
     "escape", "event", "exception", "execute", "exists", "exit", "extern", "external",
     "extract", "fetch", "file", "filter", "float", "for", "foreign", "found", "free_it",
     "from", "full", "function", "gdscode", "generator", "gen_id", "global", "goto",
     "grant", "group", "group_commit_", "group_commit_wait", "having", "help", "hour",
     "if", "immediate", "in", "inactive", "index", "indicator", "init", "inner", "input",
     "input_type", "insert", "int", "integer", "into", "is", "isolation", "isql", "join",
     "key", "lc_messages", "lc_type", "left", "length", "lev", "level", "like", "logfile",
     "log_buffer_size", "log_buf_size", "long", "manual", "max", "maximum", "maximum_segment",
     "max_segment", "merge", "message", "min", "minimum", "minute", "module_name", "month",
     "names", "national", "natural", "nchar", "no", "noauto", "not", "null", "numeric",
     "num_log_buffers", "num_log_bufs", "octet_length", "of", "on", "only", "open", "option",
     "or", "order", "outer", "output", "output_type", "overflow", "page", "pagelength",
     "pages", "page_size", "parameter", "password", "plan", "position", "post_event",
     "precision", "prepare", "primary", "privileges", "procedure", "protected", "public",
     "quit", "raw_partitions", "rdb$db_key", "read", "real", "record_version", "recreate",
     "references", "release", "release", "reserv", "reserving", "restrict", "retain",
     "return", "returning_values", "returns", "revoke", "right", "role", "rollback",
     "row_count", "runtime", "savepoint", "schema", "second", "segment", "select",
     "set", "shadow", "shared", "shell", "show", "singular", "size", "smallint",
     "snapshot", "some", "sort", "sqlcode", "sqlerror", "sqlwarning", "stability",
     "starting", "starts", "statement", "static", "statistics", "sub_type", "sum",
     "suspend", "table", "terminator", "then", "time", "timestamp", "to", "transaction",
     "translate", "translation", "trigger", "trim", "type", "uncommitted", "union",
     "unique", "update", "upper", "user", "using", "value", "values", "varchar",
     "variable", "varying", "version", "view", "wait", "wait_time", "weekday", "when",
     "whenever", "where", "while", "with", "work", "write", "year", "yearday" ])



class MDBIdentifierPreparer(compiler.IdentifierPreparer):
    reserved_words = RESERVED_WORDS
    def __init__(self, dialect):
        super(MDBIdentifierPreparer, self).__init__(dialect) 
        

dialect = MDBDialect
dialect.poolclass = pool.SingletonThreadPool
dialect.statement_compiler = MDBCompiler
dialect.schemagenerator = MDBSchemaGenerator
dialect.schemadropper = MDBSchemaDropper
dialect.defaultrunner = MDBDefaultRunner
dialect.preparer = MDBIdentifierPreparer


