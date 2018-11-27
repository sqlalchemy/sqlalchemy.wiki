#!/usr/bin/env python3

# to run:
# `pip3 install SQLAlchemy, mysql-connector-python, PyMySQL`
# then edit the `connection_dict` variable to be correct for whatever local database
# and then just run `python3 sqla_bit_boolean_col_testing.py`


import pprint, random, uuid, logging

logging.basicConfig(level="INFO", format="%(asctime)s %(threadName)-20s %(name)-35s %(levelname)-8s: %(message)s")

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import relationship
from sqlalchemy.engine.url import URL
from sqlalchemy.orm import Query
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, ForeignKey, Index, Integer, String, Boolean
from sqlalchemy.dialects.mysql.types import BIT

rootLogger = logging.getLogger("root")

connection_dict = {
    "host": "localhost",
    "username": "YOUR_USERNAME_HERE",
    "password": "YOUR_PASSWORD_HERE",
    "port": 3306,
    "database": "testing",
    "query": {},
}

class App:

    def __init__(self, logger):

        self.logger = logger

    def test_with_mysqlconnector(self):

        lg = self.logger.getChild("mysqlconnector")

        self.create_and_insert_rows_with_boolean_column("mysql+mysqlconnector", lg)

        self.print_out_rows_with_bit_column("mysql+mysqlconnector", lg)

    def test_with_pymysql(self):

        lg = self.logger.getChild("pymysql")

        self.create_and_insert_rows_with_boolean_column("mysql+pymysql", lg)

        self.print_out_rows_with_bit_column("mysql+pymysql", lg)


    def print_out_rows_with_bit_column(self, drivername, lg):
        url = URL(drivername=drivername, **connection_dict)
        Base = declarative_base()
        metadata = Base.metadata

        bitlogger = lg.getChild("bit")
        bitlogger.info("printing out rows that were created with a SQLAlchemy table that has a Boolean column, but now we use a SQLAlchemy table that has a BIT column")
        bitlogger.info("url is: `%s`", url)

        class TestTableWithBit(Base):
            __tablename__ = 'test_table'

            id = Column(Integer, primary_key=True, autoincrement=True)
            colone = Column(Integer)
            coltwo = Column(String(255))
            colthree = Column(BIT)


            def __str__(self):
                return "<TestTableWithBit id={} colone={} coltwo={} colthree={} >".format(self.id, self.colone, self.coltwo, self.colthree)

            def __repr__(self):
                return str(self)


        engine = create_engine(url)
        sm = sessionmaker(bind=engine)
        session = sm()

        bitlogger.info("engine: `%s`, session: `%s`", engine, session)

        bitlogger.info("querying for existing rows")
        # query and print out the rows
        for i in session.query(TestTableWithBit).all():
            bitlogger.info("got row: `%s`", i)

        session.close()
        engine.dispose()
        bitlogger.info("session closed, engine disposed")


    def create_and_insert_rows_with_boolean_column(self, drivername, lg):
        url = URL(drivername=drivername, **connection_dict)
        Base2 = declarative_base()
        metadata = Base2.metadata

        booleanlogger = lg.getChild("boolean")
        booleanlogger.info("creating and inserting rows with a SQLAlchemy table that has a Boolean column")
        booleanlogger.info("url is: `%s`", url)


        # same table, but BIT is now Boolean (so tinyint in mysql)
        class TestTableWithBoolean(Base2):
            __tablename__ = 'test_table'

            id = Column(Integer, primary_key=True)
            colone = Column(Integer)
            coltwo = Column(String(255))
            colthree = Column(Boolean)

            def __str__(self):
                return "<TestTableWithBoolean id={} colone={} coltwo={} colthree={} >".format(self.id, self.colone, self.coltwo, self.colthree)

            def __repr__(self):
                return str(self)


        engine2 = create_engine(url)
        sm2 = sessionmaker(bind=engine2)
        session2 = sm2()
        booleanlogger.info("engine: `%s`, session: `%s`", engine2, session2)


        # create the table with a Boolean col (tinyint)
        booleanlogger.info("calling create_all on the metadata `%s`", metadata)
        metadata.create_all(engine2)

        # truncate it
        booleanlogger.info("truncating the table to get rid of any existing rows")
        session2.execute('''TRUNCATE TABLE test_table''')
        session2.commit()

        booleanlogger.info("adding rows to table")
        # add some columns
        for i in range(2):

            row = TestTableWithBoolean(
                colone=random.randint(0, 10000),
                coltwo=uuid.uuid4().hex,
                colthree=random.choice([True, False])
                )
            booleanlogger.info("adding row `%s`", row)
            session2.add(row)

        session2.commit()

        booleanlogger.info("querying for existing rows")
        # attempt to query / print out the rows
        for i in session2.query(TestTableWithBoolean).all():
            booleanlogger.info("got row: `%s`", i)

        session2.close()
        engine2.dispose()
        booleanlogger.info("session closed, engine disposed")


if __name__ == "__main__":

    app = App(rootLogger)


    rootLogger.info("mysqlconnector test starting")
    app.test_with_mysqlconnector()
    rootLogger.info("pymysql test starting")
    app.test_with_pymysql()

