from sqlalchemy import *

# Insert your username:password below
db = create_engine('mssql://xxx:xxx@127.0.0.1/Northwind')

metadata = BoundMetaData(db)
metadata.engine.echo = True

cust_table = Table('Customers', metadata, autoload=True)
