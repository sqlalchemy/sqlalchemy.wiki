#!/usr/bin/env python

# Run these first:
# CREATE DATABASE temp;
# GRANT ALL ON temp.* TO temp@localhost IDENTIFIED BY 'temp';
#
# When you're done, this'll do:
# DELETE FROM mysql.user WHERE User = 'temp';
# DROP DATABASE temp;

from sqlalchemy import *

metadata = BoundMetaData('mysql://temp:temp@localhost/temp')
metadata.engine.echo = True

temp_table = Table('temp', metadata, Column('a', Boolean))
temp_table.create()
