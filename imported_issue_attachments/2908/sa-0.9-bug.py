#!/usr/bin/env python

import sqlalchemy
import sqlalchemy.ext.associationproxy
import sqlalchemy.ext.declarative
import sqlalchemy.orm
import sqlalchemy.schema
import zope.sqlalchemy

engine = sqlalchemy.create_engine('sqlite://', echo=True)
session = sqlalchemy.orm.scoped_session(
    sqlalchemy.orm.sessionmaker(
        extension=zope.sqlalchemy.ZopeTransactionExtension(),
    )
)
session.configure(bind=engine)
Base = sqlalchemy.ext.declarative.declarative_base()
Base.metadata.bind = engine


class Party(Base):
    __tablename__ = 'Party'
    party_id = sqlalchemy.Column(
        sqlalchemy.Integer,
        primary_key=True,
    )


class User(Party):
    __tablename__ = 'User'
    party_id = sqlalchemy.Column(
        sqlalchemy.Integer,
        sqlalchemy.schema.ForeignKey(Party.party_id),
        primary_key=True,
    )


class Group(Party):
    __tablename__ = 'Group'
    party_id = sqlalchemy.Column(
        sqlalchemy.Integer,
        sqlalchemy.schema.ForeignKey(Party.party_id),
        primary_key=True,
    )


class UserProfile(Base):
    __tablename__ = 'UserProfile'
    party_id = sqlalchemy.Column(
        sqlalchemy.Integer,
        sqlalchemy.schema.ForeignKey(User.party_id),
        primary_key=True,
    )

    user = sqlalchemy.orm.relationship(
        User,
        backref=sqlalchemy.orm.backref(
            'profile',
            cascade='all, delete-orphan',
            uselist=False,
        )
    )


class Record(Base):
    __tablename__ = 'Record'
    record_id = sqlalchemy.Column(
        sqlalchemy.Integer,
        primary_key=True,
    )
    party_id = sqlalchemy.Column(
        sqlalchemy.Integer,
        sqlalchemy.schema.ForeignKey(User.party_id),
        nullable=False,
    )

    user = sqlalchemy.orm.relationship(User)
    user2 = sqlalchemy.ext.associationproxy.association_proxy(
        'user2_intermediate', 'user')


class RecordUser2(Base):
    __tablename__ = 'RecordUser2'
    record_id = sqlalchemy.Column(
        sqlalchemy.Integer,
        sqlalchemy.schema.ForeignKey(Record.record_id),
        primary_key=True,
    )
    party_id = sqlalchemy.Column(
        sqlalchemy.Integer,
        sqlalchemy.schema.ForeignKey(User.party_id),
        nullable=False,
    )

    record = sqlalchemy.orm.relationship(
        Record,
        backref=sqlalchemy.orm.backref(
            'user2_intermediate',
            cascade='all, delete-orphan',
            uselist=False,
        )
    )
    user = sqlalchemy.orm.relationship(User)


Base.metadata.create_all()

query = session.query(Record).options(
    sqlalchemy.orm.lazyload('*'),
    sqlalchemy.orm.joinedload_all(
        Record.user,
        User.profile,
    ),
    sqlalchemy.orm.joinedload_all(
        Record.user2_intermediate,
        RecordUser2.user,
        User.profile,
    ),
)
print query.all()
