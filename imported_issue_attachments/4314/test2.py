#! /usr/bin/python3
# -*- coding: utf-8 -*-

# SQLAlchemy
from sqlalchemy                 import create_engine, MetaData, Table
from sqlalchemy                 import Column, Integer, Unicode, ForeignKey
from sqlalchemy.sql             import select
from sqlalchemy.sql.expression  import join

def main():
    """Testcase for double join."""

    # create an engine and connect to ':memory'
    engine    = create_engine('sqlite://', echo=False) #True)
    metadata  = MetaData(bind=engine)
    connect   = engine.connect()

    # the tables
    md1        = Table( "md1",       metadata,
                 Column("id",        Integer,      primary_key=True),
                 Column("sha156",    Unicode(64),  nullable=False,
                                     unique=True,  index=True))
    md2        = Table( "md2",       metadata,
                 Column("id",        Integer,      primary_key=True),
                 Column("sha256",    Unicode(64),  nullable=False,
                                     unique=True,  index=True))
    file1      = Table( "file",      metadata,
                 Column("file",      Unicode(100), primary_key=True),
                 Column("md256_id",  Integer,      ForeignKey("md1.id"),
                                     index=True))
    metadata.create_all(engine)

    # the selection
    s3 = select([file1.c.file, md1.c.id, md1.c.sha156])

    """
    # first join between file1 and md1
    s3 = s3.select_from(join(md1, file1, file1.c.md256_id == md1.c.id))

    # second join between md1 and md2
    s3 = s3.select_from(join(md1, md2, md1.c.sha156 == md2.c.sha256))
    """
    s3 = s3.select_from(join(md1, file1, file1.c.md256_id == md1.c.id).join(md1, md2, md1.c.sha156 == md2.c.sha256))

    """
    # fails:
    SELECT file.file, md1.id, md1.sha156 FROM md1
    JOIN file ON file.md256_id = md1.id, md1 # <<== here
    JOIN md2 ON md1.sha156 = md2.sha256;

    # works:
    SELECT file.file, md1.id, md1.sha156 FROM md1
    JOIN file ON file.md256_id = md1.id
    JOIN md2 ON md1.sha156 = md2.sha256;
    """

    # error occurs here in execute, when the second join in line 40 is enabled.
    # expected output: None - there are no rows defined.
    for row in connect.execute(s3):
        print("{} {} {}".format(row.id, row.file, row.sha156))

if __name__ == '__main__':
    main()
