# firebird.py
# Copyright (C) 2005, 2006, 2007 Michael Bayer mike_mp@zzzcomputing.com
#
# This module is part of SQLAlchemy and is released under
# the MIT License: http://www.opensource.org/licenses/mit-license.php

"""Firebird database backend.

This module implements the Firebird database backend for SQLAlchemy,
by default thru the `kinterbasdb` low level facilities.
"""

import sys, StringIO, string, types

from sqlalchemy import util
import sqlalchemy.engine.default as default
import sqlalchemy.sql as sql
import sqlalchemy.schema as schema
import sqlalchemy.ansisql as ansisql
import sqlalchemy.types as sqltypes
import sqlalchemy.exceptions as exceptions


class FBNumeric(sqltypes.Numeric):
    "Firebird ``NUMERIC`` datatype."

    def get_col_spec(self):
        if self.precision is None:
            return "NUMERIC"
        else:
            return "NUMERIC(%s, %s)" % ( self.precision, self.length )


class FBDecimal(FBNumeric):
    "Firebird ``DECIMAL`` datatype."

    def get_col_spec(self):
        if self.precision is None:
            return "DECIMAL"
        else:
            return "DECIMAL(%s, %s)" % ( self.precision, self.length )


class FBFloat(sqltypes.Float):
    "Firebird ``FLOAT`` datatype."

    def get_col_spec(self):
        return "FLOAT"


class FBDoublePrecision(FBFloat):
    "Firebird ``DOUBLE PRECISION`` datatype."

    def get_col_spec(self):
        return "DOUBLE PRECISION"


class FBInteger(sqltypes.Integer):
    "Firebird ``INTEGER`` datatype."

    def get_col_spec(self):
        return "INTEGER"


class FBSmallInteger(sqltypes.Smallinteger):
    "Firebird ``SMALLINT`` datatype."

    def get_col_spec(self):
        return "SMALLINT"


class FBBigInteger(FBInteger):
    """Firebird ``BIGINT`` datatype.

    Since ``BIGINT`` is a Firebird 2.0 addition, this uses the equivalent
    ``NUMERIC(18,0)`` to keep backward compatibility.
    """

    def get_col_spec(self):
        return "NUMERIC(18,0)"


class FBDateTime(sqltypes.DateTime):
    """Firebird ``TIMESTAMP`` datatype.

    Under *dialect 1* ``TIMESTAMP`` was an alias for ``DATE``, which
    was actually a ``DATE+TIME`` object. There wasn't even a
    standalone ``TIME`` datatype.

    Under *dialect 3* instead there are three distinct datatypes:

    ``TIMESTAMP``
      An exact point in time, aggregating a ``DATE`` portion and a ``TIME`` one.

    ``DATE``
      A date object, that is year/month/day.

    ``TIME``
      The time portion of a ``TIMESTAMP``, that is ``hh:mm:ss``
      possibly with a precision down to the millisecond.
    """

    def get_col_spec(self):
        return "TIMESTAMP"


class FBDate(sqltypes.Date):
    """Firebird ``DATE`` datatype.

    Under *dialect 1* this is an alias for ``TIMESTAMP``, while under
    *dialect 3* this is just its date portion.
    """

    def get_col_spec(self):
        return "DATE"


class FBTime(sqltypes.Time): # only under dialect 3
    """Firebird ``TIME`` datatype.

    This exist only under *dialect 3*.
    """
    def get_col_spec(self):
        return "TIME"


class FBText(sqltypes.TEXT):
    "Firebird ``BLOB SUB_TYPE TEXT`` datatype."

    def get_col_spec(self):
        return "BLOB SUB_TYPE TEXT"


class FBString(sqltypes.String):
    """Firebird ``VARCHAR`` datatype.

    If the `length` isn't specified this uses a textual ``BLOB``
    instead of a ``VARCHAR``.
    """

    def get_col_spec(self):
        if self.length:
            return "VARCHAR(%s)" % self.length
        else:
            return "BLOB SUB_TYPE TEXT"


class FBUnicode(sqltypes.Unicode):
    impl = FBString

    def __init__(self, length=None, encoding='UTF8'):
        super(FBUnicode, self).__init__(length=length)
        self._encoding = encoding

    def get_col_spec(self):
        if self.length:
            if self._encoding is None:
                return "VARCHAR(%s)" % self.length
            else:
                return "VARCHAR(%s) CHARACTER SET %s" % (self.length, self._encoding)
        else:
            return "BLOB SUB_TYPE TEXT"

    def convert_result_value(self, value, dialect):
        return value

    def convert_bind_param(self, value, dialect):
        return value


class FBChar(sqltypes.CHAR):
    "Firebird ``CHAR`` datatype."

    def get_col_spec(self):
        return "CHAR(%s)" % self.length


class FBNChar(FBUnicode):
    pass


class FBBinary(sqltypes.Binary):
    "Firebird ``BLOB`` datatype."

    def get_col_spec(self):
        return "BLOB"


class FBBoolean(sqltypes.Boolean):
    """Firebird equivalent of SA booleans.

    Firebird lacks a ``BOOLEAN`` datatype: this implementation uses a
    ``SMALLINT`` datatype with the usual convention of storing ``0``
    (zero) for ``False`` and ``1`` (one) for the ``True`` condition.
    """

    def get_col_spec(self):
        return "SMALLINT"

    def convert_result_value(self, value, dialect):
        if value is None:
            return None
        return value and True or False

    def convert_bind_param(self, value, dialect):
        if value is None:
            return None
        return value and 1 or 0


_satypes_to_fbd1types = {
    sqltypes.Integer : FBInteger,
    sqltypes.SmallInteger : FBSmallInteger,
    # sqltypes.BigInteger : FBBigInteger,
    sqltypes.Numeric : FBNumeric,
    sqltypes.Float : FBFloat,
    sqltypes.DateTime : FBDateTime,
    sqltypes.Date : FBDateTime,
    sqltypes.Time : FBDateTime,
    sqltypes.String : FBString,
    sqltypes.Unicode : FBUnicode,
    sqltypes.Binary : FBBinary,
    sqltypes.Boolean : FBBoolean,
    sqltypes.TEXT : FBText,
    sqltypes.CHAR: FBChar,
    sqltypes.Unicode: FBUnicode,
    }

_satypes_to_fbd3types = _satypes_to_fbd1types.copy()
_satypes_to_fbd3types.update({
    sqltypes.Date : FBDate,
    sqltypes.Time : FBTime,
    })


_fbd1names_to_fbtypes = {
      'SHORT': lambda r: FBSmallInteger(),
       'LONG': lambda r: ((r['FPREC']==0 and FBInteger()) or
                          (r['FSUBTYPE']==1 and FBNumeric(r['FPREC'], r['FSCALE'])
                           or FBDecimal(r['FPREC'], r['FSCALE']))),
       'QUAD': lambda r: FBBigInteger(),       # XXX
      'FLOAT': lambda r: FBFloat(),
       'DATE': lambda r: FBDateTime(),
       'TEXT': lambda r: FBChar(r['FLEN'], r['FENC']),
      'INT64': lambda r: FBBigInteger(),
     'DOUBLE': lambda r: FBDoublePrecision(),
  'TIMESTAMP': lambda r: FBDateTime(),
    'VARYING': lambda r: FBString(r['FLEN'], r['FENC']),
    'CSTRING': lambda r: FBChar(r['FLEN']),    # XXX
       'BLOB': lambda r: r['FSUBTYPE']==1 and FBBinary() or FBText(),
      }


_fbd3names_to_fbtypes = _fbd1names_to_fbtypes.copy()
_fbd3names_to_fbtypes.update({
       'DATE': lambda r: FBDate(),
       'TIME': lambda r: FBTime(),
      })


def descriptor():
    return {'name':'firebird',
            'description':'Firebird',
            'arguments': [('host', 'Host Server Name', None),
                          ('database', 'Database Name', None),
                          ('user', 'Username', None),
                          ('password', 'Password', None),
                          ('dialect', 'Dialect', 3),
                          ('charset', 'Charset', 'UTF8'),
                          ]}


class FBDialect(ansisql.ANSIDialect):
    def __init__(self, module=None, type_conv=200, concurrency_level=1, **params):
        """Initialize a new instance of the FBDialect class.

        By default, if `module` is not specified, the class uses the
        ``kinterbasdb`` driver to comunicate with the database server,
        that is eventually initialized with ``type_conv=200`` and
        ``concurrency_level=1`` (are overridden by keyword arguments).
        """

        self.opts = {}
        if module is None:
            import kinterbasdb as module

            if not module.initialized:
                if isinstance(type_conv, types.StringTypes):
                    type_conv = int(type_conv)
                if isinstance(concurrency_level, types.StringTypes):
                    concurrency_level = int(concurrency_level)
                module.init(type_conv=type_conv,
                            concurrency_level=concurrency_level)
        self.module = module
        ansisql.ANSIDialect.__init__(self, **params)
        self.convert_unicode = False

    def create_connect_args(self, url):
        """Extract connection arguments from the given URL."""

        opts = url.translate_connect_args(['host', 'database', 'user', 'password', 'port'])
        if opts.get('port'):
            opts['host'] = "%s/%s" % (opts['host'], opts['port'])
            del opts['port']
        opts.update(url.query)
        # pop arguments that we took at the module level
        opts.pop('type_conv', None)
        opts.pop('concurrency_level', None)

        opts.setdefault('dialect', 3)
        if isinstance(opts['dialect'], types.StringTypes):
            opts['dialect'] = int(opts['dialect'])

        self.opts = opts

        return ([], self.opts)

    def type_descriptor(self, typeobj):
        """Adapt the SA type to the Firebird specific implementation."""

        # XXX: this is not enough, given that a single engine may be
        # shared by several different connections, each one using it's
        # own dialect... but this would need checking the actual
        # *connection* dialect, not the engine-wide one.
        if self.opts['dialect'] == 3:
            sa2fb = _satypes_to_fbd3types
        else:
            sa2fb = _satypes_to_fbd1types
        return sqltypes.adapt_type(typeobj, sa2fb)

    def supports_sane_rowcount(self):
        # From http://kinterbasdb.sourceforge.net/dist_docs/usage.html
        # under "Extensions and Caveats":
        # Although KInterbasDB's Cursors implement this attribute, the
        # database engine's own support for the determination of "rows
        # affected"/"rows selected" is quirky.
        # This needs further investigation.
        return False

    def compiler(self, statement, bindparams, **kwargs):
        return FBCompiler(self, statement, bindparams, **kwargs)

    def schemagenerator(self, *args, **kwargs):
        return FBSchemaGenerator(*args, **kwargs)

    def schemadropper(self, *args, **kwargs):
        return FBSchemaDropper(*args, **kwargs)

    def defaultrunner(self, engine, proxy):
        return FBDefaultRunner(engine, proxy)

    def preparer(self):
        return FBIdentifierPreparer(self)

    # This uses LIKE operator, which is caseless.
    _HAS_TABLE_QRY = """
        SELECT count(*)
        FROM rdb$relations r
        WHERE r.rdb$relation_name LIKE ?"""

    def has_table(self, connection, table_name, schema=None):
        """Determine if the table `table_name` is known.

        This uses the ``LIKE`` operator to find out if the given
        table exists in the database metadata in a case insensitive
        way.
        """

        # This is usually good enough, but needs some larger work
        # to be perfect and handle the case where the database
        # knows about both a TABLE and a "Table"...

        c = connection.execute(self._HAS_TABLE_QRY, [table_name])
        row = c.fetchone()
        if row[0] > 0:
            return True
        else:
            return False

    _FIELD_DETAILS_QRY = """
        SELECT DISTINCT r.rdb$field_name fname,
                        r.rdb$null_flag null_flag,
                        t.rdb$type_name ftype,
                        f.rdb$field_sub_type fsubtype,
                        f.rdb$character_length flen,
                        f.rdb$field_precision fprec,
                        f.rdb$field_scale fscale,
                        e.rdb$default_collate_name fenc
        FROM rdb$relation_fields r
             JOIN rdb$fields f
               ON r.rdb$field_source=f.rdb$field_name
             JOIN rdb$types t
               ON t.rdb$type=f.rdb$field_type AND t.rdb$field_name='RDB$FIELD_TYPE'
             LEFT JOIN rdb$character_sets e
                    ON f.rdb$character_set_id=e.rdb$character_set_id
        WHERE f.rdb$system_flag=0 AND r.rdb$relation_name=?
        ORDER BY r.rdb$field_position"""

    _KEY_CONSTRAINT_QRY = """
        SELECT se.rdb$field_name sename
        FROM rdb$relation_constraints rc
             JOIN rdb$index_segments se
               ON rc.rdb$index_name=se.rdb$index_name
        WHERE rc.rdb$constraint_type=? AND rc.rdb$relation_name=?"""

    _FOREIGNKEY_DETAILS_QRY = """
        SELECT rc.rdb$constraint_name cname,
               cse.rdb$field_name fname,
               ix2.rdb$relation_name rname,
               se.rdb$field_name sename
        FROM rdb$relation_constraints rc
             JOIN rdb$indices ix1
               ON ix1.rdb$index_name=rc.rdb$index_name
             JOIN rdb$indices ix2
               ON ix2.rdb$index_name=ix1.rdb$foreign_key
             JOIN rdb$index_segments cse
               ON cse.rdb$index_name=ix1.rdb$index_name
             JOIN rdb$index_segments se
               ON se.rdb$index_name=ix2.rdb$index_name
                  AND se.rdb$field_position=cse.rdb$field_position
        WHERE rc.rdb$constraint_type=? AND rc.rdb$relation_name=?
        ORDER BY se.rdb$index_name, se.rdb$field_position"""

    def reflecttable(self, connection, table):
        """Reflect the given ``table`` querying details from the ``connection.
        """

        tablename = table.case_sensitive and table.name or table.name.upper()

        # get primary key fields
        c = connection.execute(self._KEY_CONSTRAINT_QRY, ["PRIMARY KEY", tablename])
        pkfields =[r['SENAME'] for r in c.fetchall()]

        # get all of the fields for this table

        def lower_if_possible(name):
            # Remove trailing spaces: FB uses a CHAR() type,
            # that is padded with spaces
            name = name.rstrip()
            # If its composed only by upper case chars, use
            # the lowered version, otherwise keep the original
            # (even if stripped...)
            lname = name.lower()
            if lname.upper() == name and not ' ' in name:
                return lname, False
            return name, True

        # Pick up the right mapping for the current dialect
        if connection.connection.connection.dialect == 3:
            n2t = _fbd3names_to_fbtypes
        else:
            n2t = _fbd1names_to_fbtypes

        c = connection.execute(self._FIELD_DETAILS_QRY, [tablename])
        row = c.fetchone()
        if not row:
            raise exceptions.NoSuchTableError(table.name)

        while row:
            origname = row['fname']
            name,cs = lower_if_possible(origname)

            args = [name]

            if row['fenc']:
                row['fenc'] = row['fenc'].rstrip()

            # map the FB data type to the right class
            args.append(n2t[row['ftype'].rstrip()](row))

            kw = {}
            kw['primary_key'] = name in pkfields
            kw['case_sensitive'] = cs

            table.append_column(schema.Column(*args, **kw))
            row = c.fetchone()

        # get the foreign keys
        c = connection.execute(self._FOREIGNKEY_DETAILS_QRY, ["FOREIGN KEY", tablename])
        fks = {}
        while True:
            row = c.fetchone()
            if not row: break

            cname, cs = lower_if_possible(row['cname'])
            try:
                fk = fks[cname]
            except KeyError:
                fks[cname] = fk = ([], [], cs)
            rname, cs = lower_if_possible(row['rname'])
            schema.Table(rname, table.metadata, case_sensitive=cs,
                         autoload=True, autoload_with=connection)
            fname, cs = lower_if_possible(row['fname'])
            refspec = rname + '.' + lower_if_possible(row['sename'])[0]
            fk[0].append(fname)
            fk[1].append(refspec)

        fkc = schema.ForeignKeyConstraint
        for name, value, cs in fks.iteritems():
            table.append_constraint(fkc(value[0], value[1],
                                        name=name, case_sensitive=cs))

    def last_inserted_ids(self):
        return self.context.last_inserted_ids

    def do_rollback(self, connection):
        "Perform a ``ROLLBACK`` on the `connection`."

        connection.rollback(True)

    def do_commit(self, connection):
        "Perform a ``COMMIT`` on the `connection`."

        connection.commit(True)

    def connection(self):
        """Return a managed DBAPI connection from this SQLEngine's connection pool."""

        c = self._pool.connect()
        c.supportsTransactions = 0
        return c

    def dbapi(self):
        return self.module


class FBCompiler(ansisql.ANSICompiler):
    """Firebird specific idiosincrasies"""

    def visit_alias(self, alias):
        "Override to not use the AS keyword which FB 1.5 does not like."

        self.froms[alias] = self.get_from_text(alias.original) + " " + self.preparer.format_alias(alias)
        self.strings[alias] = self.get_str(alias.original)

    def visit_function(self, func):
        if len(func.clauses):
            super(FBCompiler, self).visit_function(func)
        else:
            self.strings[func] = func.name

    def visit_insert(self, insert):
        """``INSERT`` s are required to have the primary keys be explicitly present.

         mapper will by default not put them in the insert statement
         to comply with autoincrement fields that require they not be
         present. So, put them all in for all primary key columns.
         """

        for c in insert.table.primary_key:
            if not self.parameters.has_key(c.key):
                self.parameters[c.key] = None
        return ansisql.ANSICompiler.visit_insert(self, insert)

    def visit_select_precolumns(self, select):
        """Emit ``FIRST``/``SKIP``/``DISTINCT`` accordingly with the `select` statement."""

        result = ""
        if select.limit:
            result += " FIRST %d "  % select.limit
        if select.offset:
            result +=" SKIP %d "  %  select.offset
        if select.distinct:
            result += " DISTINCT "
        return result

    def limit_clause(self, select):
        """Already taken care of in the `visit_select_precolumns` method."""

        return ""

    def default_from(self):
        """Called when a ``SELECT`` statement has no froms, and no ``FROM`` clause is to be appended.

        For Firebird, this needs a ``FROM rdb$database`` added to the ``SELECT``.
        """

        return " FROM rdb$database"


class FBSchemaGenerator(ansisql.ANSISchemaGenerator):
    def get_column_specification(self, column, **kwargs):
        colspec = self.preparer.format_column(column)
        colspec += " " + column.type.engine_impl(self.engine).get_col_spec()

        default = self.get_column_default_string(column)
        if default is not None:
            colspec += " DEFAULT " + default

        if not column.nullable or column.primary_key:
            colspec += " NOT NULL"

        return colspec

    def visit_sequence(self, sequence):
        self.append("CREATE GENERATOR %s" % sequence.name)
        self.execute()


class FBSchemaDropper(ansisql.ANSISchemaDropper):
    def visit_sequence(self, sequence):
        self.append("DROP GENERATOR %s" % sequence.name)
        self.execute()


class FBDefaultRunner(ansisql.ANSIDefaultRunner):
    def exec_default_sql(self, default):
        c = sql.select([default.arg], from_obj=["rdb$database"], engine=self.engine).compile()
        return self.proxy(str(c), c.get_params()).fetchone()[0]

    def visit_sequence(self, seq):
        return self.proxy("SELECT gen_id(" + seq.name + ", 1) FROM rdb$database").fetchone()[0]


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


class FBIdentifierPreparer(ansisql.ANSIIdentifierPreparer):
    def __init__(self, dialect):
        super(FBIdentifierPreparer,self).__init__(dialect, omit_schema=True)

    def _reserved_words(self):
        return RESERVED_WORDS


dialect = FBDialect
