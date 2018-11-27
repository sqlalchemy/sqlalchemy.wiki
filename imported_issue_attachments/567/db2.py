# db2.py - sqlalchemy backend engine for ibm db2 
# Copyright (C) 2007 - Robert Lujo, Zagreb, Croatia (codename: ulr1, mail: trebor74hr@gmail.com)
#   This module is part of SQLAlchemy and is released under
#   the MIT License: http://www.opensource.org/licenses/mit-license.php
#
# Log:
#   ulr1 070318 
#       initial work, copied mysql impl (combined all other too)
#       based on (win32, xp home): 
#        - pydb2 1.0 and db2 7.2
#        - sqlalchemy 0.3.4 
#        - python 2.3.4 
#       refs (help locally installed): 
#        - sql reference - file:///C|/Programme/SQLLIB/doc/html/db2s0/frame3.htm#index
#        - create table for types (file:///C|/Programme/SQLLIB/doc/html/db2s0/sqls0621.htm#HDRHCTABL)
#        - testing on db2 7.2 prompt ...
#        - sqlalchemy 0.3.4 code and doc
#
#
# Notes: 
#   - not processed: ulr1 070422 db2 unique cols can't be nullable (see fix in test.orm.nitofwork.unicodetest)
#   - not processed: float params can't process int values (see fix in orm.??) and vice versa

import sys, StringIO, string, types, re, datetime

from sqlalchemy import sql,engine,schema,ansisql
from sqlalchemy.engine import default
import sqlalchemy.types as sqltypes
import sqlalchemy.exceptions as exceptions

try:
    import DB2 as db2
except:
    db2 = None

# -------------------------------------------

ILLEGAL_INITIAL_CHARACTERS = ansisql.ILLEGAL_INITIAL_CHARACTERS.copy()
ILLEGAL_INITIAL_CHARACTERS.add("_")

# -------------------------------------------

class DB2Numeric(sqltypes.Numeric):
    def get_col_spec(self):
        if not self.precision:
            return "NUMERIC"
        else:
            return "NUMERIC(%(precision)s, %(length)s)" % {'precision': self.precision, 'length' : self.length}


# NOTE: db2 double/float type is same type, but float spec can have precision, so I choose FLOAT as default spec
class DB2Float(sqltypes.Float):
    def get_col_spec(self):
        if self.precision is not None:
            return "FLOAT(%(precision)s)" % {'precision': self.precision}
        else:
            return "FLOAT"


class DB2Integer(sqltypes.Integer):
    def get_col_spec(self):
        return "INTEGER"

class DB2BigInteger(DB2Integer):
    def get_col_spec(self):
        return "BIGINT"

class DB2SmallInteger(sqltypes.Smallinteger):
    def get_col_spec(self):
        return "SMALLINT"


# TODO: converter from sql-db2 date/time/timestamp values and back - datetime objects, see sqllite, see PG1DateTime
class DateTimeMixin(object):
    def convert_bind_param(self, value, dialect):
        #print 362, type(value), value
        if value is None:
            return None
        else:
            if hasattr(value, "isoformat"):
                # datetime:
                #    >>> y = d.datetime(2007,1,3,23,33,14,1234)
                #    >>> str(y)
                #        '2007-01-03 23:33:14.001234'
                #    > db2 values timestamp('2007-01-03 23:33:14.001234')
                #    2007-01-03-23.33.14.001234
                #    NOTE: works without microseconds too
                # time:
                #    # NOTE: db2 time doesn't have microseconds, use tst instead
                #    >>> z = d.time(10,20,30)
                #    >>> str(z)
                #    '10:20:30'            
                #    > db2 values time('10:20:30')
                #    10:20:30
                # date:
                #    >>> x = d.date(2007, 1, 3)            
                #    >>> str(x)
                #    '2007-01-03'
                #    > db2 values date('2007-01-03')
                #    2007-01-03            
                return str(value)
            else:
                assert type(value) is str
                return value

    def _convert_result_value(self, value, dialect, exp_type):
        if value is None:
            return None
        assert type(value) is str, str(value)
    
        # TODO: datedelta: 0001-01-03 - not processed, timedelta in db2??
        #       convert to datedelta/timedelta value, e.g.
        #       datetime.time(value.seconds/60/60, value.seconds/60%60, value.seconds - (value.seconds/60*60))
        # >db2 values timestamp('2007-01-03 23:33:14.001234')-timestamp('2007-01-02 00:00:00.0000')
        #  1233314,001234 - microseconds?
        # >db2 values time('23:33:14')-time('00:00:00')
        #  233314, - meaning: hhmmss
        # >db2 values date('2008-02-03')-date('2007-01-01')
        #   10102, - meaning: ymmdd 
        # >NOTE: days(<date>) can be used to make diff in days between 2 dates
        if value.count("-")==2:
            #2007-01-03
            dt_values = value.split('-')
            dt_type   = datetime.date
        elif value.count("-")==3:
            #2007-01-03-23.33.14.001234
            dt_values = list(value.split('-'))
            dt_values = dt_values[:3] + dt_values[3].split('.')
            dt_type   = datetime.datetime
        elif value.count(":")==2:
            #10:20:30
            dt_values = value.split(':')
            dt_type   = datetime.time
        else:
            assert False, value
        #print 382, dt_values, type(dt_values), dt_type
        assert dt_type==exp_type, "%s, exp %s, got %s" % (value, exp_type, dt_type)
        dt_values = map(int, dt_values)
        return dt_type(*dt_values)
    
# some testing
# >>> tests = "2007-01-03", "10:20:30", "2007-01-03-23.33.14.001234"
# >>> # not done: delta: 0001-01-03
# >>> for test in tests:
# ...    r = convert(test)
# ...    print test, type(test), r, type(r), str(r), test==str(r)
class DB2Datetime(DateTimeMixin, sqltypes.DateTime):
    def get_col_spec(self):
        return "TIMESTAMP"
    def convert_result_value(self, value, dialect):
        return self._convert_result_value(value, dialect, datetime.datetime)

class DB2Time(DateTimeMixin, sqltypes.Time):
    def get_col_spec(self):
        return "TIME"
    def convert_result_value(self, value, dialect):
        return self._convert_result_value(value, dialect, datetime.time)

class DB2Date(DateTimeMixin, sqltypes.Date):
    def get_col_spec(self):
        return "DATE"
    def convert_result_value(self, value, dialect):
        return self._convert_result_value(value, dialect, datetime.date)

class DB2Text(sqltypes.TEXT):
    # NOTE: What with .binary like in mysql (here "FOR BIT DATA" can be applied)
    # NOTE: unicode by DBCLOB is also an option

    def get_col_spec(self):
        if not self.length:
            # NOTE: If varchar is longer than 254 then order by/group by should be applied
            #       because of class MutableTypesTest(UnitOfWorkTest): length can't be 100
            return "VARCHAR(200)" 
        else:
            if self.length<32600:
                return "VARCHAR(%(length)s)" % {'length' : self.length}
            else:
                # NOTE: default size type is in K (kilobytes)
                #       bigger than 1GB must be defined as NOT LOGGED
                #       if to be compressed then COMPACT 
                return "CLOB (%(length)s K)" % {'length' : int(self.length/1024.)+1}
    
class DB2String(sqltypes.String):
    # TODO: binary "FOR BIT DATA" - look at mysql
    # long varchar max 32700
    # varchar() max 32672
    def get_col_spec(self):
        assert self.length<=32670, "%s %s(%s)" % (self, self.length, vars(self))
        return "VARCHAR(%(length)s)" % {'length' : self.length}

class DB2Char(sqltypes.CHAR):
    # TODO: binary "FOR BIT DATA" - look at mysql
    def get_col_spec(self):
        assert self.length<254
        return "CHAR(%(length)s)" % {'length' : self.length}

class DB2Binary(sqltypes.Binary):
    # NOTE: could be also VARCHAR FOR BIT DATA, GRAPHIC, VARGRAPHIC, BLOB
    def get_col_spec(self):
        if not self.length:
            # NOTE: LONG VARCHAR max size is 32700
            # NOTE: when col is longer than 254 then can't be used in 'group by/order by'
            # NOTE: 2000/LONG VARCHAR because of sql/testtypes.py. I tryed before with 500, 2000 (good)
            #return "VARCHAR(2000) FOR BIT DATA" 
            return "LONG VARCHAR FOR BIT DATA" 
        else:
            if self.length<32600:
                return "VARCHAR(%(length)s) FOR BIT DATA" % {'length' : self.length}
            else:
                # NOTE: default size type is in K (kilobytes)
                #       bigger than 1GB must be defined as NOT LOGGED
                #       if to be compressed then COMPACT 
                return "BLOB (%(length)s K)" % {'length' : int(self.length/1024.)+1}


    def convert_result_value(self, value, dialect):
        #print 302, type(value), repr(value), str(value)
        if value is None:
            return None
        else:
            # pydb2 returns hex values in normal strings, we need to convert them back in hex values
            # e.g. '8002637069636B6C65..'-> '\0x80\0x02\0x63\0x70\0x69\0x63\0x6B\0x6C\0x65..'
            # TODO: improve, simplify with 	binascii.a2b_hex(hexstr), while PYDB2/DB2.PY uses binascii.b2a_hex(strval) to convert result to this?
            buf = value
            out = []
            assert (len(value)%2)==0, value
            while buf:
                s = '0x'+buf[:2]
                buf = buf[2:]
                out.append(chr(eval(s)))
            #print 317, "val=", type(val), value
            #print 318, "out=", type(out), ["%02X" % ord(ch) for ch in out]
            return "".join(out)

    def convert_bind_param(self, value, dialect):
        #print 315, type(value), "".join(["%02X" % ord(ch) for ch in value])
        return value


class DB2Boolean(sqltypes.Boolean):
    def get_col_spec(self):
        return "SMALLINT"                               
    def convert_result_value(self, value, dialect):    
        if value is None:                              
            return None                                
        return value and True or False                 
    def convert_bind_param(self, value, dialect):      
        if value is True:                              
            return 1                                   
        elif value is False:                           
            return 0                                   
        elif value is None:                            
            return None                                
        else:                                          
            return value and True or False             

# NOTE: BOOLEAN, DATETIME and similar could be probably defined with distinct or custom types (structured types, distinct types) in db2
# TODO: implement enum like this: 
#       , JOB CHAR(5) CHECK (JOB IN ('Sales','Mgr','Clerk')),
# NOTE: didn't use GRAPHIC() max 127, VARGRAPHIC() max 16336, LONG VARGRAPHIC max 16350
# TODO: What with unicode, DBCLOB like sqltypes.NCHAR
# TODO: what with datalink, ref, custom types (distinct/struct types), subtypes - subclassing custom types), subtables, summary tables etc.

# -------------------------------------------

colspecs = {
    #sqltypes.BIGinteger : DB2BigInteger,
    sqltypes.Integer : DB2Integer,
    sqltypes.Smallinteger : DB2SmallInteger,
    sqltypes.Numeric : DB2Numeric,
    sqltypes.Float : DB2Float,
    sqltypes.DateTime : DB2Datetime, 
    sqltypes.Date : DB2Date,
    sqltypes.Time : DB2Time,
    sqltypes.String : DB2String,
    sqltypes.Binary : DB2Binary,
    sqltypes.Boolean : DB2Boolean,
    sqltypes.TEXT : DB2Text,
    sqltypes.TIMESTAMP : DB2Datetime,
    sqltypes.CHAR: DB2Char,
    # TODO: orm.mapper.testunicodeget 
    # sqltypes.Unicode : DB2Unicode, # see mssql 
    }

ischema_names = {
    'SMALLINT'  : DB2SmallInteger,
    'INTEGER'   : DB2Integer,
    'INT'       : DB2Integer,
    'BIGINT'    : DB2BigInteger,
    'CHAR'      : DB2Char,
    'CHARACTER' : DB2Char,
    'VARCHAR'   : DB2String,
    'LONG VARCHAR': DB2Text,
    'CLOB'      : DB2Text,
    'DEC'       : DB2Numeric,
    'DECIMAL'   : DB2Numeric,
    'NUM'       : DB2Numeric,
    'NUMERIC'   : DB2Numeric,
    'FLOAT'     : DB2Float,
    'DOUBLE'    : DB2Float,
    'DOUBLE PRECISION' : DB2Float,
    'REAL'      : DB2Float,
    'TIMESTAMP' : DB2Datetime,
    'DATE'      : DB2Date,
    'TIME'      : DB2Time,
    'BLOB'      : DB2Binary,
    }

# -------------------------------------------

def descriptor():
    return {'name':'db2',
            'description':'DB2 backend based on PyDB2-1.1.0.4',
            'arguments':[
                ('dsn',"Database Name",None),
                ('uid',"Database Username",None),
                ('pwd',"Database Password",None),
            ]}

# -------------------------------------------
def case_lower_or_upper(name):
    return name in (name.lower(), name.upper())


# -------------------------------------------
def get_table_name(table_name):
    """ return uppercase for searching in db """
    # NOTE: if the case is the all upper/lower then return uppercase, else don't change anything, see _requires_quotes
    if type(table_name) is str:
        if case_lower_or_upper(table_name):
            return table_name.upper()
        else:
            return table_name.upper() 
    else:
        return str(table_name).upper()

# -------------------------------------------

class DB2ExecutionContext(default.DefaultExecutionContext):
    def post_exec(self, engine, proxy, compiled, parameters, **kwargs):
        if getattr(compiled, "isinsert", False):
            last_id=proxy("VALUES identity_val_local()").fetchone()[0]
            if last_id is not None:
                last_id = int(last_id)
            self._last_inserted_ids = [last_id]

# -------------------------------------------

class DB2Dialect(ansisql.ANSIDialect):
    def __init__(self, module = None, **kwargs):
        if module is None:
            self.module = db2
        else:
            self.module = module
        ansisql.ANSIDialect.__init__(self, **kwargs)

    def create_connect_args(self, url):
        """ Connection string: db2://<usr>:<pwd>@/<dbname> 
            note that there is no host, while each db should be registred on local 
            machine with db2 client config tool, something like odbc dsn registration.
        """
        opts = dict(
            #dsn=url.host,
            dsn=url.database,
            uid=url.username,
            pwd=url.password,
            #threaded = self.threaded
            )

        # TODO: other options for db2 connection:
        #     autoCommit  = 0 # no auto-commit mode 
        #     connectType = 1 # single database per Unit of Work
        #   check SingletonThreadPool at the end of file - there can be threading connect 
        #   option connectType defined in pydb2 (1,2,3,4) - def is 2
        opts.update(url.query)
        return [[], opts]

    def create_execution_context(self):
        return DB2ExecutionContext(self)

    def type_descriptor(self, typeobj):
        return sqltypes.adapt_type(typeobj, colspecs)

    def supports_sane_rowcount(self):
        return True

    def compiler(self, statement, bindparams, **kwargs):
        return DB2Compiler(self, statement, bindparams, **kwargs)

    def schemagenerator(self, *args, **kwargs):
        return DB2SchemaGenerator(*args, **kwargs)

    def schemadropper(self, *args, **kwargs):
        return DB2SchemaDropper(*args, **kwargs)

    def preparer(self):
        return DB2IdentifierPreparer(self)

    def do_executemany(self, c, statement, parameters, context=None):
        """ just like in pg/ora"""
        rowcount = 0
        for param in parameters:
            c.execute(statement, param)
            rowcount += c.rowcount
        if context is not None:
            context._rowcount = rowcount
    

    #def do_execute(self, cursor, statement, parameters, **kwargs):
    #    try:
    #        cursor.execute(statement, parameters)
    #    except DB2.Error, o:
    #        #if o.args[0] == 2006 or o.args[0] == 2014:
    #        #    cursor.invalidate()
    #        raise o

    def get_default_schema_name(self, connection):
        if not hasattr(self, '_default_schema_name'):
            self._default_schema_name = connection.scalar("select current schema FROM SYSIBM.SYSDUMMY1", None)
        return self._default_schema_name

    # TODO: any need for "def set_default_schema_name(self):"

    def dbapi(self):
        return self.module

    def has_table(self, connection, table_name):
        # NOTE: db2 returns tablenames/cols in upercase, but support case sensitivity. 
        #       table find is defined on upper==upper, 
        #       thus if two tables like "Table1", TABLE1 exists there will be a problem.
        sqlcmd = ("select TABNAME from syscat.tables where type='T' and tabschema=? and upper(tabname)=?")
        cursor = connection.execute(sqlcmd, (self.get_default_schema_name(connection), get_table_name(table_name)))
        rows = cursor.fetchall()
        assert len(rows) in (0,1), "table %s found in db %d times. Possible reason 'same' table name in diff cases (%s)" % (table_name, len(rows), str(rows))
        return bool(len(rows)==1)

    # -------------------------------------------
    def reflecttable(self, connection, table):
        # db2 is case insensitive
        sql_colnames=(  "colname"       #
                      , "keyseq"        # ZA PRIMARNI KLJUC - !=0 1,2,3, ...
                      , "typename"      #
                      , "nulls"         #
                      , "length"        #
                      , "scale"         #
                      , "default"       # [with] DEFAULT VALUE, what with sequences??
                      , "identity"      # Y/N
                      , "generated"     # ' '/
                      , "codepage"      # for char* fields
                      , "logged"        # for *lob data - default is logged     
                      , "compact"       # for *lob data - default is not compact
                      , "remarks"       # comments                              
                      )
        # Get base columns
        if table.schema is not None:
            current_schema = table.schema
        else:
            current_schema = self.get_default_schema_name(connection)
        #print 223, current_schema, table.name, table.schema
        # TODO: use params or dict string fmt %()s
        # TODO: for adding pk in run new select - filter by keyseq>0 and order by keyseq
        sqlcmd = ("select %s from syscat.columns where tabschema='%s' and upper(tabname)='%s' ORDER BY COLNO"
                   % (",".join(sql_colnames), 
                      current_schema, get_table_name(table.name))) # removed .upper(), .upper()
        #print 231, sqlcmd
        c = connection.execute(sqlcmd)
        rows = c.fetchall()
        if not rows:
            raise exceptions.NoSuchTableError(table.name)

        #found_table = False
        for row in rows:
            # TODO: just playing around, do as all other do, just like this:
            #   (name, type, nullable, primary_key, default) = (str(row[0]), str(row[1]), row[2] == 'YES', row[3] == 'PRI', row[4])
            class Coldef:
                pass
                
            coldef = Coldef()
            assert len(row)==len(sql_colnames)
            for i in range(len(sql_colnames)):
                setattr(coldef, sql_colnames[i], row[i])
            primary_key = coldef.keyseq>0
            nullable    = (coldef.nulls=='Y')
            precision   = coldef.length
            scale       = coldef.scale

            coltype_fun=ischema_names.get(coldef.typename)
            if coltype_fun is None:
                raise Exception("column type %s not in %s" % (coldef.typename, ischema_names.keys()))
            if precision>0:
                if scale>0:
                    coltype = coltype_fun(precision, scale)
                else:
                    coltype = coltype_fun(precision)
            else:
                # NOTE: for binary codepage==0 else is something else
                if coltype in (DB2Char, DB2Text, DB2String) and coldef.codepage==0:
                    coltype_fun = DB2Binary
                coltype = coltype_fun() # DB2String is default??

            # TODO: default value from coldef.default - only if fixed value
            colargs= []
            if coldef.default:
                #print 228, coldef.default
                colargs.append(schema.PassiveDefault(sql.text(coldef.default)))
            #if ucase or lcase then do lcase, else leave mixed case
            if case_lower_or_upper(coldef.colname): 
                coldef.colname = coldef.colname.lower()
            
            # TODO: check primary??
            table.append_column(schema.Column(coldef.colname, coltype, 
                                              primary_key=primary_key, nullable=nullable,
                                              *colargs))
            # PKEYS
            if primary_key: 
                table.primary_key.add(table.c[coldef.colname])

        # FKEYS
        # based on oracle code
        # but in oracle: one record one column, and in db2 one record one ref.key - columns listed in one field per table
        c = connection.execute("""
                                SELECT CONSTNAME
                                    , FK_COLNAMES
                                    , REFTABSCHEMA
                                    , REFTABNAME
                                    , PK_COLNAMES
                                    , DELETERULE
                                    , UPDATERULE
                                    , REFKEYNAME
                                    , DEFINER
                                    , COLCOUNT
                                FROM SYSCAT.REFERENCES 
                                WHERE TABSCHEMA='%s' AND upper(TABNAME)='%s'
                               """ % (current_schema, get_table_name(table.name))) # removed .upper(), .upper()

        fks = {}
        while True:
            row = c.fetchone()
            if row is None:
                break
            (cons_name, local_columns, remote_schema, remote_table, remote_columns,
             delete_rule, update_rule, refkeyname,definer,colcount) = row

            # TODO: any better way to turn x = "    test    test2    test3  " to ['test', 'test2', 'test3']
            # TODO: case problem, see problem in has_table ... for each column name do lower only when case_lower_or_upper() ... see usage of case_lower_or_upper before
            # TODO: make inner fun
            remote_table = remote_table.lower()
            local_columns  = local_columns.strip().lower().split(" ") 
            local_columns = [col for col in local_columns if col]
            
            remote_columns = remote_columns.strip().lower().split(" ")   
            remote_columns = [col for col in remote_columns if col]           
            
            #print 229, colcount, len(local_columns), len(remote_columns)
            #print 230, local_columns, remote_columns
            assert colcount==len(local_columns)==len(remote_columns)
            assert colcount>0
            fk = ([], [])
            for local_column, remote_column in zip(local_columns, remote_columns):
                # NOTE: This is probably: if refered table doesn't exists in sqlalchemy repository then load definition from db
                schema.Table(remote_table, table.metadata, autoload=True, autoload_with=connection, schema=remote_schema)
                fk[0].append(local_column)
                fk[1].append(".".join([remote_table, remote_column]))
                fks[cons_name] = fk

        for name, value in fks.iteritems():
            #print 232, table.name, value, name, str(table.columns), [str(col) for col in table.columns]
            table.append_constraint(schema.ForeignKeyConstraint(value[0], value[1], name=name))

        # TODO: what with delete_rule, update_rule, refkeyname,definer,colcount
        # TODO: Add other constraints - see MSSQL
        # TODO: what about other info like mysql->tabletype, db2 can hold some extra table options ... 


# -------------------------------------------

class DB2Compiler(ansisql.ANSICompiler):

    def default_from(self):
        """called when a SELECT statement has no froms, and no FROM clause is to be appended.  
        gives Oracle a chance to tack on a "FROM DUAL" to the string output. """
        return " FROM SYSIBM.SYSDUMMY1"


    def limit_clause(self, select):
        """ NOTE: db2 limitation - 'fetch first' isn't legal in every form of subselect """
        sqlcmd=""
        if not (select.offset in (None, 0)):
            raise NotImplementedError("Db2 driver doesn't support offset in sql (offset=%d)" % (select.offset, ))
        if select.limit!=0: # , "limit=%s" % select.limit
            sqlcmd+=" FETCH FIRST " + str(select.limit) + " ROWS ONLY"
        return sqlcmd


    def for_update_clause(self, select):
        if select.for_update == 'read':
            return " FOR READ ONLY"
        else:
            # NOTE: Not implemented yet: db2 supports columns specification: FOR UPDATE [OF <colname> (,<colname>)+]
            return super(DB2Compiler, self).for_update_clause(select)


    def visit_function(self, func):
        if len(func.clauses):
            super(DB2Compiler, self).visit_function(func)
        else:
            # TODO: solve this better?
            # Db2 standard functions: CURRENT_TIME, CURRENT_TIMESTAMP, CURRENT_DATE, 
            #                         LOCALTIME, LOCALTIMESTAMP, CURRENT_USER, SESSION_USER, USER
            if func.name.lower() in ("current_date", 'current_timestamp', 'current_time'):
                self.strings[func] = func.name.lower().replace("current_", "current ")
                #print 366, self.strings[func], func.name, func.type, func.packagenames #, func.clauses
            else:
                # TODO: not checked: what if function isn't std and it hasn't got any params, use the name only? 
                self.strings[func] = func.name

    # TODO: varchar/clob/blob by can't be in group by/order by if longer than 254 chars - one can make substr but currently don't know exactly how:
    #  file:///C|/Programme/SQLLIB/doc/html/db2s0/grpby.htm#HDRGRPBY
    #  file:///C|/Programme/SQLLIB/doc/html/db2s0/orderby.htm#HDRORDERBY
    #
    #  order by - The length attribute of each sort-key must not be more than 
    #             255 characters for a character column or 127 characters for a graphic column 
    #             (SQLSTATE 42907), and cannot have a data type of LONG VARCHAR, LONG 
    #             VARGRAPHIC, BLOB, CLOB, DBCLOB, DATALINK, distinct type on any of these 
    #             types, or structured type (SQLSTATE 42907).
    #  group by - The length attribute of each grouping expression must not be 
    #             more than 255 bytes (SQLSTATE 42907). A grouping expression cannot include a 
    #             scalar-fullselect (SQLSTATE 42822) or any function that is variant or has an 
    #             external action (SQLSTATE 42845).
    def visit_select(self, select):
        print 381, "select"
        # TODO: table.offset can be implemented like for oracle ... subselect and ...
        return super(DB2Compiler, self).visit_select(select)

    def visit_compound_select(self, select):
        print 382, "select-compound"
        # TODO: table.offset can be implemented like for oracle ... subselect and ...
        return super(DB2Compiler, self).visit_compound_select(select)

# -------------------------------------------
def get_index_name_db(index):
    index_name = index.name
    if len(index_name)>18:
        index_name = index_name.replace("ix_", "") #remove ix_
        index_name = index_name.replace("_", "")
        index_name = index_name.replace("-", "") 
    if len(index_name)>18:    
        index_name = index_name[:18]
    print 271, index_name
    return index_name
        
# -------------------------------------------
        
class DB2SchemaGenerator(ansisql.ANSISchemaGenerator):

    def visit_index(self, index):
        """ SQLError: (Error) ('42622', -107, '[IBM][CLI Driver][DB2/NT] 
            SQL0107N  The name 'IX_TESTS_CATEGORY_ID' is too long.  The maximum length is '18'.  
            SQLSTATE=42622\r\n') 'CREATE INDEX ix_tests_category_id ON tests (category_id)' ()
        FASTFIX: Implementation copied from ansisql :(
        TODO: do this properly - probably in ansisql. class column() ix_ ...
        """
        self.append('CREATE ')
        if index.unique:
            self.append('UNIQUE ')
        # FASTFIX: with get_index_name_db
        self.append('INDEX %s ON %s (%s)' \
                    % (get_index_name_db(index), self.preparer.format_table(index.table),
                       string.join([self.preparer.format_column(c) for c in index.columns], ', ')))
        #print 272, sqlcmd
        self.execute()


    def get_column_default_string(self, column):
        #print 2740, column, column.type, dir(column)
        #print 2749, column.default, type(column.default), dir(column.default)
        if isinstance(column.default, schema.PassiveDefault):
            # TODO: can be solved with dbapi.NUMBER==column.type.get_dbapi_type(module i.e. dbapi)
            #print 274, column.default.arg, column.type, type(column.default.arg)
            if type(column.default.arg) is str:
                if (isinstance(column.type, sqltypes.Integer) or 
                    isinstance(column.type, sqltypes.Numeric) or 
                    isinstance(column.type, sqltypes.Smallinteger) or 
                    isinstance(column.type, sqltypes.Boolean) or 
                    isinstance(column.type, sqltypes.Float)):
                    #print 2741
                    return str(column.default.arg) # no ''
                else: # default - with ''
                    #print 2742
                    return repr(column.default.arg)
            else:
                #print 2743, column.default.arg, self._compile(column.default.arg, None)
                return str(self._compile(column.default.arg, None))
        else:
            return None

    
    # -------------------------------------------
    def get_column_specification(self, column, override_pk=False, first_pk=False):
        t = column.type.engine_impl(self.engine)
        colspec  = self.preparer.format_column(column) 
        colspec += " " + column.type.engine_impl(self.engine).get_col_spec()
        default = self.get_column_default_string(column)
        #print 225, t, column, column.type, default, type(default)
        if default is not None:
            # I supose this is implementation of default-values "constant" way
            # NOTE: If default value/spec is ommitted then some "default-default" values depending on types are used (table 19
            #       file:///C|/Programme/SQLLIB/doc/html/db2s0/sqls0604.htm#TBLCRTDEFD).
            # default-values 
            #|--+-constant---------------------------------------------+-----|
            #   +-datetime-special-register----------------------------+
            #     CURRENT DATE, CURRENT TIME, or CURRENT TIMESTAMP
            #   +-USER-------------------------------------------------+
            #   +-NULL-------------------------------------------------+
            #   '-cast-function--(--+-constant------------------+---)--'
            #                       +-datetime-special-register-+
            #                       '-USER----------------------'
            colspec += " DEFAULT " + default

        if column.nullable:
            if column.primary_key:
                print "TODO: warning, primary %s is nullable, and will be converted to notnull" % column.name
                column.nullable = False
            elif column.unique:
                print "TODO: warning, unique column %s is nullable, and will be converted to notnull" % column.name
                column.nullable = False
                            
        if not column.nullable: # NOTE: DB2 specific if primary
            colspec += " NOT NULL"
        
        if column.primary_key and len(column.foreign_keys)==0 and first_pk and column.autoincrement and isinstance(column.type, sqltypes.Integer):
            # mssql: if column.primary_key and column.autoincrement and isinstance(column.type, sqltypes.Integer) and not column.foreign_key:
            if hasattr(column, 'sequence'):
                colspec += " GENERATED BY DEFAULT AS IDENTITY (START WITH %s, INCREMENT BY %s)" % (column.sequence.start or 1, column.sequence.increment or 1)
            else:
                colspec += " GENERATED BY DEFAULT AS IDENTITY (START WITH 1, INCREMENT BY 1)"
        # NOTE: Some db2 doc (create table):
        #    CONSTRAINT <name> ... (one of, but "CONSTRAINT <name>" may be ommited)):
        #      PRIMARY KEY - only if one key is defined as primary key
        #      UNIQUE
        #      FOREIGN KEY ... 
        #      CHECK(check condition) - e.g. check(salary+bonus>30000) - like assert
        #    
        #    FOREIGN KEY:
        #    [constraint <cons_name>] foreign key (local_colname[,local_colname]*)
        #    references <ref_tablename> [(ref_colname[,ref_colname]*)] - must be primary or unique in ref table
        #                                                              - if ommited then primary key is used
        #    optional - rule-clause:
        #      on delete {no action (default) | restrict | cascade | set null}
        #      on update {no action (default) | restrict }
        #    
        # TODO: other options - see column type classes before implementing this:
        #          LOGGED (default)/NOT LOGGED (useful for *lob)
        #          COMPACT/NOT COMPACT (default) (useful for *lob)
        return colspec

    # TODO: not implemented ... specific db2 options must start with db2_, see mysql
    # def post_create_table(self, table):
    #     args = ""
    #     for k in table.kwargs:
    #         if k.startswith('db2_'):
    #             opt = k[6:]
    #             args += " %s=%s" % (opt.upper(), table.kwargs[k])
    #     return args
    
    # NOTE: db2 has sequences, but IDENTITY used instead, see ora/pg for normal sequences
    # def visit_sequence(self, sequence):
    #     if not self.engine.dialect.has_sequence(self.connection, sequence.name):
    #         self.append("CREATE SEQUENCE %s" % self.preparer.format_sequence(sequence))
    #         self.execute()


class DB2SchemaDropper(ansisql.ANSISchemaDropper):
    def visit_index(self, index):
        # FASTFIX: with get_index_name_db
        self.append("\nDROP INDEX " + get_index_name_db(index))
        #print 273, "\nDROP INDEX " + get_index_name_db(index)
        self.execute()

    # NOTE: db2 has sequences, but IDENTITY used instead, see ora/pg for normal sequences
    # def visit_sequence(self, sequence):
    #     if self.engine.dialect.has_sequence(self.connection, sequence.name):
    #         self.append("DROP SEQUENCE %s" % sequence.name)
    #         self.execute()

class Db2DefaultRunner(ansisql.ANSIDefaultRunner):
    # ora: is this needed since there is default from
    def exec_default_sql(self, default):
        c = sql.select([default.arg], from_obj=["SYSIBM.SYSDUMMY1"], engine=self.engine).compile()
        return self.proxy(str(c), c.get_params()).fetchone()[0]
    
    # NOTE: db2 has sequences, but IDENTITY used instead, see ora/pg for normal sequences
    # def visit_sequence(self, seq):
    #     return self.proxy("SELECT " + seq.name + ".nextval FROM DUAL").fetchone()[0]


class DB2IdentifierPreparer(ansisql.ANSIIdentifierPreparer):

    def _illegal_initial_characters(self):
        return ILLEGAL_INITIAL_CHARACTERS

    def _requires_quotes(self, value, case_sensitive):
        """return true if the given identifier requires quoting.
        db2: if the case is the all upper/lower then no quoting - uppercase will be saved in db"""
        return \
            value in self._reserved_words() \
            or (value[0] in self._illegal_initial_characters()) \
            or bool(len([x for x in str(value) if x not in self._legal_characters()])) \
            or (case_sensitive and not case_lower_or_upper(value))
            #value not in (value.lower(), value.upper())
            

    # TODO: Check if needed
    #def __init__(self, dialect):
    #    super(DB2IdentifierPreparer, self).__init__(dialect, initial_quote='"', final_quote='"')

    # TODO: determine DB2's escaping rules
    #      something like this ' || chr(ascii('')) || '"
    #      or do ascii with python ord("")
    # def _escape_identifier(self, value):
    #     return value
        
    # TODO: Check if needed (this is from pg):
    # def _fold_identifier_case(self, value):
    #     return value.lower()
    # def _unquote_identifier(self, value):
    #     if value[0] == self.initial_quote:
    #         value = value[1:-1].replace('""','"')
    #     return value

    # TODO: Check if needed (this is from fb):
    # def _reserved_words(self):
    #     return RESERVED_WORDS

dialect = DB2Dialect
# TODO: Check if needed - there can be threading connect option connectType defined in pydb2 (1,2,3,4) - def is 2
# poolclass = pool.SingletonThreadPool


