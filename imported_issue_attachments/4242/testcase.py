import cx_Oracle
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.sql.expression import func


# This works fine
conn = cx_Oracle.connect("conn_str")
cursor = conn.cursor()
result = cursor.execute("SELECT trunc(sysdate, :day) - :back FROM DUAL",
                        {'day': 'dd', 'back': 1}).fetchall()
cursor.close()
conn.close()

# This throws a bad precision specifier error.
some_engine = create_engine("oracle+cx_oracle://conn_str")
Session = sessionmaker(bind=some_engine)
session = Session()
session.query(func.trunc(func.sysdate(), 'dd') - 1).all()