"""
You'll need to run:
CREATE DATABASE temp;
GRANT ALL ON temp.* to temp@localhost IDENTIFIED BY 'temp';

When you're done:
DELETE FROM mysql.user WHERE User = 'temp';
DROP DATABASE temp;


"""

from sqlalchemy import *

metadata=BoundMetaData("mysql://temp:temp@localhost/temp")
metadata.engine.echo=True

field_t=Table(
    "fields",metadata,
    Column("id",Integer,primary_key=True),
    )

field_t.create()



