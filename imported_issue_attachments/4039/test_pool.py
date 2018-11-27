'''
Setup instructions for Python 3.4 or 3.5 (will probably work for any version of 3):
pip install sqlalchemy=='1.1.12'
pip install mysqlclient

Additionally, have a MySQL server running; I have MySQL version 5.6.33 on Ubuntu 14.04
'''
from sqlalchemy import create_engine #import create_engine

engine = create_engine.poo("mysql://username:password@localhost:port/dbname?charset=utf8mb4", pool_pre_ping=True) #attempt to create engine

'''
ERROR PRODUCED FROM THIS:
Traceback (most recent call last):
  File "test.py", line 10, in <module>
    engine = create_engine("mysql://username:password@localhost:port/dbname?charset=utf8mb4", pool_pre_ping=True)
  File "/home/hclent/anaconda3/lib/python3.5/site-packages/sqlalchemy/engine/__init__.py", line 387, in create_engine
    return strategy.create(*args, **kwargs)
  File "/home/hclent/anaconda3/lib/python3.5/site-packages/sqlalchemy/engine/strategies.py", line 160, in create
    engineclass.__name__))
TypeError: Invalid argument(s) 'pool_pre_ping' sent to create_engine(), using configuration MySQLDialect_mysqldb/QueuePool/Engine.  Please check that the keyword arguments are appropriate for this combination of components.
'''