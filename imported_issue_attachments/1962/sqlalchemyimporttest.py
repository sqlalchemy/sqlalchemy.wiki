#Some imports do not run on 0.6.X versions. (tested 6.4, 6.5)

import sqlalchemy

#This failed on 0.6.4 and 0.6.5
from sqlalchemy.databases.mysql import MSEnum

#However this is executed properly
from sqlalchemy.databases import mysql
assert mysql.MSEnum
