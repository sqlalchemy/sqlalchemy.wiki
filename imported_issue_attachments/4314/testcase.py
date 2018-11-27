#! /usr/bin/python3
# -*- coding: utf-8 -*-

#   system stuff
from os.path        import isfile
from glob           import glob

# SQLAlchemy
from sqlalchemy.sql.expression import join
from sqlalchemy.sql import select
from sqlalchemy     import create_engine, MetaData, Table

def main():
    """Testcase for double join."""
    path_to_source_db = 'filekeys.db'
    path_to_target_db = 'filekeys-number2.db'

    # generate in mem database to attach two sqlite databases to.
    engine  = create_engine('sqlite://', echo=True) #True) # echo=False
    engine.execute("attach database '{}' as source".format(path_to_source_db))
    engine.execute("attach database '{}' as target".format(path_to_target_db))
    metadata_source = MetaData(schema='source', bind=engine)
    metadata_target = MetaData(schema='target', bind=engine)

    # source
    s_Fileinfo      = Table('fileinfo',      metadata_source, autoload=True)
    s_Md256         = Table('md256',         metadata_source, autoload=True)
    s_connection    = engine.connect()
    # target
    t_Fileinfo      = Table('fileinfo',      metadata_target, autoload=True)
    t_Md256         = Table('md256',         metadata_target, autoload=True)

    # get the list of source files
    source_files  = []
    for filename in glob("*"):
        if isfile(filename):
            source_files.append(filename)

    s1 = select([s_Md256.c.sha256, s_Fileinfo.c.filename])
    s1 = s1.select_from(join(s_Md256, s_Fileinfo, s_Fileinfo.c.md256_id == s_Md256.c.id))
    s1 = s1.where(s_Fileinfo.c.filename.in_(source_files[:2]))
    print("*** first query start ***")

    count_row = 0
    source_sha256 = []
    source_rows  = set()
    for row in s_connection.execute(s1):
        print("{:<25} {}".format(row.filename, row.sha256))
        source_sha256.append(row.sha256)
        count_row += 1
    print("*** first query ended ***")
    print()

    """
    # generated - FAILS
    SELECT source.fileinfo.filename, source.md256.id AS s_id, source.md256.id AS t_id, source.md256.sha256 FROM source.md256
    JOIN source.fileinfo ON source.fileinfo.md256_id = source.md256.id, source.md256  # <<<< fails here with extra ', source.md256'
    JOIN target.md256 ON source.md256.sha256 = target.md256.sha256
    WHERE source.fileinfo.filename IN ('filekeys.db', 'filekeys-number2.db');
    WHERE source.fileinfo.filename IN (?, ?)

    error is:
    sqlalchemy.exc.OperationalError: (sqlite3.OperationalError) ambiguous column name: source.md256.id
    [SQL: 'SELECT source.fileinfo.filename, source.md256.id AS s_id, source.md256.id AS t_id, source.md256.sha256
    FROM source.md256
    JOIN source.fileinfo ON source.fileinfo.md256_id = source.md256.id, source.md256
    JOIN target.md256 ON source.md256.sha256 = target.md256.sha256
    WHERE source.fileinfo.filename IN (?, ?)']
    [parameters: ('filekeys_declarative.py', 'filekeys.db')]


    # works:
    #SELECT source.fileinfo.filename, source.md256.id AS s_id, target.md256.id AS t_id, source.md256.sha256 FROM source.md256
    SELECT source.fileinfo.filename, source.md256.id AS s_id, source.md256.id AS t_id, source.md256.sha256 FROM source.md256
    JOIN source.fileinfo ON source.fileinfo.md256_id = source.md256.id
    JOIN target.md256 ON source.md256.sha256 = target.md256.sha256
    WHERE source.fileinfo.filename IN ('filekeys.db', 'filekeys-number2.db');
    """

    # The idea is to construct a bridge between these two attached database via
    # source.md256.sha256 = target.md256.sha256
    # as soon as a second join comes into to play, the generated SQL code
    # is going bananas.
    s3 = select([s_Fileinfo.c.filename, s_Md256.c.id.label("s_id"),
                 s_Md256.c.id.label("t_id"), s_Md256.c.sha256])
    s3 = s3.where(s_Fileinfo.c.filename.in_(source_files[:2]))
    s3 = s3.select_from(join(s_Md256, s_Fileinfo, s_Fileinfo.c.md256_id == s_Md256.c.id))

    # this second join destroys the query
    s3 = s3.select_from(join(s_Md256, t_Md256,    s_Md256.c.sha256 == t_Md256.c.sha256))

    print("*** second query start ***")

    # error occurs here in execute, when the second join in line 87 is enabled.
    for row in s_connection.execute(s3):
        print("{} {}".format(int(row.t_id), row.filename))
    print("*** second query ended ***")

if __name__ == '__main__':
    main()
