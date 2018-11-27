#!/usr/bin/python
# -*- coding: latin-1 -*-
"""
The table schema used here can be replicated with :

CREATE TABLE [Table_2](
	[column3] [nchar](10) NOT NULL,
 CONSTRAINT [PK_Table_2] PRIMARY KEY  
(
	[column3] ASC
) ON [PRIMARY]
) ON [PRIMARY]
GO

CREATE TABLE [Table_1](
	[column1] [nchar](10) NOT NULL,
	[column2] [nchar](10) NULL,
 CONSTRAINT [PK_Table_1] PRIMARY KEY  
(
	[column1] ASC
) ON [PRIMARY]
) ON [PRIMARY]
GO

ALTER TABLE [Table_1]  WITH CHECK ADD  CONSTRAINT [FK_Table_1_Table_2] FOREIGN KEY([column1])
REFERENCES [Table_2] ([column3])

ALTER TABLE [Table_1] CHECK CONSTRAINT [FK_Table_1_Table_2]
GO

    
"""


from sqlalchemy.exceptions import SQLError, InvalidRequestError
from sqlalchemy.logging import SADeprecationWarning
import warnings, logging

warnings.simplefilter("ignore",SADeprecationWarning)

logging.basicConfig(level = logging.INFO)
log = logging.getLogger("todatabase")

from sqlalchemy.ext.sqlsoup import SqlSoup
connectionString = "mssql://test:test@localhost/test?use_scope_identity=0"

def testErrorWithForeignKey():
    """
    Due to the metadata being populated only when we access
    the db object (i think), trying to use a table which
    has a FK to another table we haven't used before raises
    a InvalidRequestError.
    Accessing the other table first populates the metadata
    and clears the problem
    """
    log.info("Using %s as connection string" % connectionString)
    db = SqlSoup(connectionString)

    try:
        db.Table_1
        raise Exception("Should fail since Table_2 isn't in metadata")
    except InvalidRequestError:
        log.info("Raised exception InvalidRequestError as 'expected'")
        pass
    
    db.Table_2
    db.Table_1


def testErrorWithUnicode():
    """
    To solve the previous error we can ask db._metadata to reflect .
    This should populate the metadata.
    The problem is then that the table names are in unicode, and when
    sqlsoup tries to create the type, it uses a unicode string as
    class name.
    """
    log.info("Using %s as connection string" % connectionString)
    db = SqlSoup(connectionString)

    try:
        db.Table_1
        raise Exception("Should fail since Table_2 isn't in metadata")
    except InvalidRequestError:
        log.info("Raised exception InvalidRequestError as 'expected'")
        pass

    db._metadata.reflect()
    db.Table_1
    db.Table_2


if __name__ == '__main__':
    testErrorWithForeignKey()
    testErrorWithUnicode()
