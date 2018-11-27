import sys
import psycopg
from psycopg import new_type, register_type, STRING

# ODBC;DSN=PostgreSQL Unicode;DATABASE=test_be_1;SERVER=localhost;PORT=5432;SSLMODE=prefer;A6=;A7=100;A8=8192;B0=254;B1=8190;BI=2;C2=dd_;CX=1b8103a9

conn = psycopg.connect(host='localhost', port='5432', database='test', user='xxx', password='xxx')

if not conn:
	print("Failed to establish connection...")

curs = conn.cursor()

curs.execute("SET client_encoding TO 'UTF-8';")

curs.execute("CREATE TABLE unicode_test (idval SERIAL, dataval CHARACTER VARYING(250));")

sql = "INSERT INTO unicode_test VALUES (%(idval)s, %(dataval)s)"
parms = {'idval' : 1, 'dataval' : u'Unicode Data'}

curs.execute(sql, parms)
