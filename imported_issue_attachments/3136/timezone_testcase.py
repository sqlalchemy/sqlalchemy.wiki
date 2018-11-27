#!/usr/bin/env python
from __future__ import print_function
import datetime as dt
import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.exc import OperationalError


Base = declarative_base()


class UTC(dt.tzinfo):

    def utcoffset(self, obj):
        return dt.timedelta()

    def dst(self, obj):
        return dt.timedelta()

    def tzname(self, obj):
        return u'UTC+00:00'

utc = UTC()


def _utcnow(arg):
    return dt.datetime.now(utc)

def _naive_utcnow(arg):
    return dt.datetime.utcnow()


class NaiveTimestamp(Base):
    __tablename__ = 'naive_timestamps'

    id = sa.Column(sa.Integer, primary_key=True)
    timestamp = sa.Column(sa.DateTime(timezone=False), default=_naive_utcnow)


class AwareTimestamp(Base):
    __tablename__ = 'aware_timestamps'

    id = sa.Column(sa.Integer, primary_key=True)
    timestamp = sa.Column(sa.DateTime(timezone=True), default=_utcnow)


if __name__ == '__main__':
    print("SQLAlchemy version:", sa.__version__)
    connect_uri = ('mysql+mysqldb://root@localhost/test_timestamp'
                   '?unix_socket=/tmp/mysql.sock')
    engine = sa.create_engine(connect_uri, echo=True)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    Session = orm.sessionmaker(bind=engine)
    session = Session()
    print("Adding naive datetime object ({})".format(dt.datetime.utcnow()))
    session.add(NaiveTimestamp())
    try:
        session.commit()
    except OperationalError:
        print("Commit failed, rolling back.")
        session.rollback()
    print("Adding timezone aware datetime object ({})".format(
            dt.datetime.now(utc)))
    session.add(AwareTimestamp())
    try:
        session.commit()
    except OperationalError:
        print("Commit failed, rolling back.")
        session.rollback()
    print("Disabling STRICT_TRANS_TABLES...")
    session.execute("set @@sql_mode='no_engine_substitution';")
    print("Adding naive datetime object ({})".format(dt.datetime.utcnow()))
    session.add(NaiveTimestamp())
    try:
        session.commit()
    except OperationalError:
        print("Commit failed, rolling back.")
        session.rollback()
    print("Adding timezone aware datetime object ({})".format(
            dt.datetime.now(utc)))
    session.add(AwareTimestamp())
    try:
        session.commit()
    except OperationalError:
        print("Commit failed, rolling back.")
        session.rollback()
