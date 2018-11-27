from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import logging

DB_CONNECT_STRING='mysql+pymysql://%s:%s@%s/%s?charset=utf8'

VIP_DB_HOSTNAME='127.0.0.1'
VIP_DB_USERNAME='mysql'
VIP_DB_PASSWORD='mysql'
VIP_DB_SCHEMA='main'
SQLALCHEMY_DATABASE_URI=DB_CONNECT_STRING%(VIP_DB_USERNAME, VIP_DB_PASSWORD, VIP_DB_HOSTNAME, VIP_DB_SCHEMA)

if __name__ == '__main__':
	logging.basicConfig()
	
	logging.getLogger('sqlalchemy.pool').setLevel(logging.DEBUG)

	e = create_engine(SQLALCHEMY_DATABASE_URI)

	Session = sessionmaker(bind=e)

	session = Session()
	session.execute('select 1')
	session.commit()

	session = Session()
	session.execute('select 1')
	session.commit()
