#!/usr/bin/env python

# Requirements:
#     Flask==0.10.1
#     Flask_SQLAlchemy==1.0
#     SQLAlchemy==0.9.4
# history_meta from SQLAlchemy examples, get it with:
#     curl -O https://bitbucket.org/goodscloud/sqlalchemy/raw/master/examples/versioning/history_meta.py

from flask import Flask
from flask.ext.sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://goodscloud:goodscloud@localhost:5432/goodscloud_test'
db = SQLAlchemy(app)

import sqlalchemy
print sqlalchemy

from sqlalchemy import Column, ForeignKey
from sqlalchemy import Integer
from sqlalchemy.orm import backref

from history_meta import Versioned
from history_meta import versioned_session

from flask.ext.sqlalchemy import _SignallingSession
versioned_session(_SignallingSession)


class SubclassEquivalenceMixIn(object):
    """
    When the history mapper is determining which tables it needs to save
    history entries for, it calls ``attributes.get_history``. That in turn
    fetches the current state from the database, which finds instances of
    regular classes from the models file. But in the classes used for the
    API here, we are inheriting from those models. This means that when
    SQLAlchemy compares the current database state (using regular classes)
    with the state created by these API classes, it is comparing two diff-
    erent classes for equivalence.

    Once we are on SQLAlchemy 0.10, we should check if this is still a problem.

    Prevents ``ValueError: list.remove(x): x not in list`` exceptions.
    """
    def __eq__(self, other):
        return isinstance(self, type(other)) and self.id == other.id


foo_bar = db.Table('foo_bar', db.metadata,
    Column(
        'foo_id',
        Integer,
        ForeignKey('foo.id', ondelete='CASCADE'),
        nullable=False,
        primary_key=True,
    ),
    Column(
        'bar_id',
        Integer,
        ForeignKey('bar.id', ondelete='CASCADE'),
        nullable=False,
        primary_key=True,
    ),
)


class Foo(Versioned, db.Model):
    __tablename__ = 'foo'
    id = Column(Integer, primary_key=True)


class Bar(Versioned, db.Model):
    __tablename__ = 'bar'
    id = Column(Integer, primary_key=True)

    foos = db.relationship(
        'Foo',
        secondary=foo_bar,
        backref=backref('bars', enable_typechecks=False),
        enable_typechecks=False,
    )


class APIBar(Bar, SubclassEquivalenceMixIn):
    """A subclass used for the API"""
    pass


db.drop_all()
db.create_all()

db.session.add(Bar(foos=[Foo()]))
db.session.commit()
db.session.expunge_all()

db.engine.echo = True

db.session.query(APIBar).one().foos = []
db.session.commit()
