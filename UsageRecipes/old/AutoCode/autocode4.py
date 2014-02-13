from sqlalchemy import *

# autocode.py
#
# Author(s): Christophe de Vienne <cdevienne@gmail.com>
#            Paul Johnson
#            Svilen Dobrev (sdobrev at sistechnology.com)
#            Simon Pamies (s.pamies at banality.de)
#
# Based on autocode.py by Paul Johnson
# (http://www.sqlalchemy.org/trac/wiki/UsageRecipes/AutoCode)
#
# Improvements (spamies):
#   * Make schema selection possible
#   * Make table selection possible
#   * Generate some example code
#   * Add some more useful options
#
# Improvements over autocode2.py (sdobrev):
#   * Simplified
#   * Including PostGres support
#   * Including SQlite support
# 
# Improvements over the original autocode.py (cdevienne):
#   * Takes arguments on the command line to select the dburl and
#   the output destination
#   * Replace a bunch of database specific types by generic ones.
#   This is incomplete as it feats only my needs for a mysql to mssql
#   database conversion.
#   * Output the indexes and ForeignKeyConstraints (including multi-columns
#   ones) correctly
#
# The resulting script is directly usable (ie import and create/use the tables)
# with my testing database (a legacy mysql db with about 140+ tables, 140+
# foreign keys, 170+ indexes), after applying patches
# http://www.sqlalchemy.org/trac/ticket/662 and
# http://www.sqlalchemy.org/trac/ticket/663 on a 0.3.9 release.
#

#  sdobrev:
#  metadata stuff from:
#  http://sqlzoo.cn/howto/source/z.dir/tip137084/i12meta.xml
#
#    sqlite: SELECT * FROM sqlite_master WHERE type='table'
#        tables and indexes
#    pg: SELECT tablename FROM pg_tables WHERE tableowner = current_user
#    mysql: show tables
#        ????????????
#    ms? SQLserver: SELECT * FROM sysobjects WHERE xtype='U'
#        see also sp_table and table sysobjects
#    access: SELECT Name FROM MSysObjects WHERE Type=1 AND Flags=0
#    oracle: SELECT * FROM cat
#        see also user_tables and user_catalog
#    sybase: SELECT * FROM sysobjects WHERE type='U'
#    mimer:  SELECT * FROM information_schema.tables WHERE table_type='BASE TABLE'
#    db2: SELECT * FROM syscat.tables WHERE tabschema = '<schemaname>'


########################################

class AutoLoader:
    pass

#######

from sqlalchemy.databases import postgres
class AutoLoader4postgress( AutoLoader):
    coltypes = dict( (v,k) for k,v in postgres.pg2_colspecs.iteritems() )
    
    # XXX schema-name???
    
    sql4tables = text( "SELECT tablename FROM pg_tables WHERE schemaname = 'public'")
    sql4indexes = text( "SELECT indexname, tablename, indexdef FROM pg_indexes" )
    def __init__( me, db):
        me.table_names = [ (name,None) for (name,) in db.execute( me.sql4tables) ]
        me._indexes = ix = {}
        for name,tbl_name,sqltext in db.execute( me.sql4indexes):
            ix.setdefault( tbl_name, [] ).append( (name,sqltext) )

    def _index_from_def( me, name, sqltext, table):
        #CREATE UNIQUE INDEX name ON "tablename" USING btree (columnslist)
        unique = ' UNIQUE ' in sqltext
        cols = sqltext.split(' (')[1].split(')')[0].split(',')
        cols = [ table.columns[ cname.strip().replace('"', '') ] for cname in cols]
        name = name.encode( 'utf-8')
        return Index( name, unique=unique, *cols )

    def indexes( me, table):
        return [ me._index_from_def( name, sqltext, table)
                    for name,sqltext in me._indexes.get( table.name, () )
                ]
                
postgres.PGDialect.autoloader = AutoLoader4postgress

#######

from sqlalchemy.databases import mssql
class AutoLoader4mssql( AutoLoader):
    coltypes = dict( (v,k) for k,v in mssql.MSSQLDialect.colspecs.iteritems() )
    def __init__( me, db):
        from sqlalchemy.databases import information_schema
        itables = information_schema.tables
        sqltext = select(
                [itables.c.table_name, itables.c.table_schema],
                itables.c.table_schema==dburl.database
            )
        me.table_names = db.execute( sqltext)

    def indexes( me, table): return table.indexes
    
mssql.MSSQLDialect.autoloader = AutoLoader4mssql

#######

from sqlalchemy.databases import sqlite
class AutoLoader4sqlite( AutoLoader4postgress):
    sqlite_master = '''\
CREATE TABLE sqlite_master (
  type TEXT,
  name TEXT,
  tbl_name TEXT,
  rootpage INTEGER,
  sql TEXT
);'''

    coltypes = dict( (v,k) for k,v in sqlite.colspecs.iteritems() )
    sql4tables  = text( "SELECT name FROM sqlite_master WHERE type='table'")
    sql4indexes = text( "SELECT name,tbl_name,sql FROM sqlite_master WHERE type='index'" )
    #CREATE UNIQUE INDEX name ON "tablename" USING btree (columnslist)

sqlite.SQLiteDialect.autoloader = AutoLoader4sqlite

# Nice print stuff
tab = 4*' '

def textclause_repr( self):
    return 'text( %r)' % self.text

def table_repr( self):
    return 'Table( ' + (',\n'+tab).join( [ '%r, metadata' % self.name ]
                + [ repr(x) for x in self.columns]
                + [ repr(x) for x in self.constraints if not isinstance( x, PrimaryKeyConstraint)]
                + (self.schema != None and [tab+"schema='%s'" % self.schema] or [])
            )

def column_repr( self):
    kwarg = []
    if self.key != self.name: kwarg.append( 'key')
    if self._primary_key:   kwarg.append( 'primary_key')
    if not self.nullable:   kwarg.append( 'nullable')
    kwarg2 = []
    if self.onupdate:       kwarg2.append( 'onupdate')
    if self.default:        kwarg2.append( 'default')
    name = self.name
    type = self.type
    lines  = [ '    Column( %(name)r, %(type)r' % locals() ]
    lines += [ repr(x) for x in self.constraints ]
    ks = ', '.join( '%s= %r' % (k, getattr(self, k)) for k in kwarg )
    if ks: lines.append( ks)
    ks = ', '.join( '%s= %r' % (k, getattr(self, k)) for k in kwarg2 )
    if ks: lines.append( ks)
    return (',\n'+4*tab).join( lines) + ' )'

def foreignkeyconstraint_repr( self):
    return '    ForeignKeyConstraint( ' + ', '.join( [
                repr( [x.parent.name for x in self.elements] ),
                repr( [x._get_colspec() for x in self.elements] ),
                'name= ' + repr(self.name)
            ]) + ' )'

def repr_index( index, tvarname):
    name = index.name
    return '    Index( ' + ', '.join( [ repr( index.name) ]
        +[ '%s.c.%s' % (tvarname, c.name) for c in index.columns]
        +[ 'unique= ' + repr(index.unique)]
    ) + ' )'


sql._TextClause.__repr__ = textclause_repr
schema.Table.__repr__ = table_repr
schema.Column.__repr__ = column_repr
schema.ForeignKeyConstraint.__repr__ = foreignkeyconstraint_repr

#########

def printout(message, filehandle):
    """ Will print to stdout if filehandle is None """

    if filehandle is None:
        print message
    filehandle.write(message)

USAGE = """usage: autocode4.py [options]

Generates python code for a given database schema.

options:
    -h, --help                      Show this help
    -u URL,         --url URL       Database url (e.g.: postgres://postgres:user@password/Database)
    -o FILE,        --output FILE   Where to put the output (default is stdout)
    -s NAME,        --schema NAME   Name of the schema to output (default is 'default')
    -t T1,T2,.. ,   --tables T1,T2  Name of tables to inspect (default is 'all') 
    -i              --noindex       Do not generate index information
    -e              --example       Generate code as example code
"""

HEADER = """
## File autogenerated by autocode4.py
## see http://www.sqlalchemy.org/trac/wiki/UsageRecipes/AutoCode

from sqlalchemy import *
metadata = MetaData()
"""

FOOTER = """
# some example usage
if __name__ == '__main__':
    url = '%(url)s'
    dburl = engine.url.make_url(url)
    db = create_engine(url)
    metadata = BoundMetaData(db)

    # set metadata for %(tablename)s
    %(tablename)s._metadata = metadata
    
    # fetch first item from %(tablename)s
    s = %(tablename)s.select()
    rs = s.execute()
    for row in rs:
        print row
"""

if __name__ == '__main__':

    import sys, getopt, os
    
    args, longargs = ('hu:o:s:t:i', ['help', 'url=', 'output=', 'schema=', 'tables=', 'noindex'])

    try:
        optlist, args = getopt.getopt(sys.argv[1:], args, longargs)
    except getopt.GetoptError:
        print >>sys.stderr, 'Error: Unknown arguments.'
        print >>sys.stderr, USAGE
        sys.exit(255)
    
    if len(optlist)==0:
        print >>sys.stderr, 'Error: No arguments passed.'
        print >>sys.stderr, USAGE
        sys.exit(0)

    url, output, schema, tables, filehandle, noindex, example = (None, None, 'default', None, None, None, False)
    for opt, arg in optlist:
        if opt in ['-h', '--help']:
            print >>sys.stderr, USAGE
            sys.exit(0)
            
        if opt in ['-u', '--url']:
            url = arg

        if opt in ['-i', '--noindex']:
            noindex = True

        if opt in ['-e', '--example']:
            example == True
            
        if opt in ['-o', '--output']:
            output = arg

            if os.path.exists(output):
                print >>sys.stderr, 'Output file exists - it will be overwritten!'
                resp = raw_input('Overwrite (Y/N): ')
                if resp.strip().lower() != 'y':
                    print "Aborted."
                    sys.exit(0)

                else: os.unlink(output)

            filehandle = open(output, 'w')
            
        if opt in ['-s', '--schema']:
            schema = arg
            
        if opt in ['-t', '--tables']:
            tables = arg.split(',')

    dburl = engine.url.make_url(url)
    db = create_engine(url)
    try:
        autoloader = db.dialect.__class__.autoloader
    except AttributeError:
        print >>sys.stderr, 'Error: Unsupported db.dialect: ' + str(db.dialect)
        sys.exit(3)

    autoloader = autoloader(db)

    printout(HEADER, filehandle)

    metadata = BoundMetaData(db)

    tablenames = autoloader.table_names
    if tables != None:
        tablenames = [(t.strip(), schema) for t in tables]
    
    for tname,schema in tablenames:
        tname = tname.encode( 'utf-8')
        print >>sys.stderr, "Generating schema for table %s" % tname
        table = Table(tname, metadata, schema=schema, autoload=True)
        for c in table.columns:
            c.type = autoloader.coltypes[ c.type.__class__ ]()

        printout('\n\n%s %s %s' % (tname, '=', repr(table)), filehandle)

        if noindex != True:
            pindexes = (',\n'+tab).join(repr_index( index, tname)
                                        for index in autoloader.indexes( table) )
            if pindexes: 
                printout(',\n'+tab+pindexes, filehandle)

        else: printout(',', filehandle)
        printout(')', filehandle)

    # print some example
    printout('\n' + FOOTER % {'url' : url, 'tablename' : tablenames[0][0]}, filehandle)
    
    if filehandle != None: 
        printout("\n", filehandle)
        filehandle.close()
        print >>sys.stderr, "Output written to %s" % output

# vim:ts=4:sw=4:expandtab
