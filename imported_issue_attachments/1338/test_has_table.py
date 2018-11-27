from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine('mysql://myuser@localhost/mydb', echo=True)
Session = sessionmaker(bind=engine)
session = Session()
from sqlalchemy.databases.mysql import MySQLDialect
ms=MySQLDialect()
ms.has_table(session,'footable')

