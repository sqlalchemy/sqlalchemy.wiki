from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.sql.schema import Column, ForeignKey
from sqlalchemy.sql.sqltypes import Integer, Text

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:////tmp/test.db'
db = SQLAlchemy(app)
app.config['SQLALCHEMY_ECHO'] = True


class Email(db.Model):
    id = Column('id', Integer, primary_key=True)

class BaseEvent(db.Model):
    __tablename__ = 'base_event'

    id = Column('id', Integer, primary_key=True)
    event_type = Column(Text(), nullable=False)
    email_id = Column(Integer, ForeignKey('email.id', ondelete='CASCADE'), nullable=False)
    email = db.relationship('Email', backref=db.backref('base_events', cascade='all, delete-orphan'))

    __mapper_args__ = {
        'polymorphic_on': event_type,
        'polymorphic_identity': 'base',
    }


class Event1(BaseEvent):
    __mapper_args__ = {
        'polymorphic_identity': 'type1'
    }
    email = db.relationship('Email', backref=db.backref('events_1', cascade='all, delete-orphan'))

class Event2(BaseEvent):
    __mapper_args__ = {
        'polymorphic_identity': 'type2'
    }
    email = db.relationship('Email', backref=db.backref('events_2', cascade='all, delete-orphan'))

################

db.create_all()

sess = db.session
em1 = Email()
em2 = Email()
sess.add_all([em1, em2])
sess.commit()

#########


ev1 = Event1(email_id=em1.id, event_type='type1')
ev2 = Event2(email_id=em1.id, event_type='type2')
sess.add_all([ev1, ev2])
sess.commit()

# now select from backrefs based on polymorphic identity
events_1 = em1.events_1

# this should return 1, it returns 2 :(
assert len(events_1) == 1, "Got unrelated related rows not discriminated by polymorphic_identity"

