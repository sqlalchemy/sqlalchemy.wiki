#!/usr/bin/env python
from sqlalchemy import *
from sqlalchemy.orm import *

db = create_engine('mssql://user:passwd@host/dbname')
metadata = MetaData(bind = db)
metadata.reflect()
