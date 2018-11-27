import sqlalchemy as sa
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.ext.associationproxy import association_proxy

Base = declarative_base()


class Event(Base):
    __tablename__ = 'events'

    id = sa.Column(sa.Integer, primary_key=True)


class Division(Base):
    __tablename__ = 'divisions'

    id = sa.Column(sa.Integer, primary_key=True)
    event_id = sa.Column(sa.ForeignKey('events.id'), nullable=False)

    event = sa.orm.relationship(Event, backref='divisions')


class EventTeam(Base):
    __tablename__ = 'eventteams'

    team_id = sa.Column(sa.ForeignKey('teams.id'), primary_key=True)
    division_id = sa.Column(sa.ForeignKey('divisions.id'), primary_key=True)

    event = association_proxy('division', 'event')
    division = sa.orm.relationship(Division, backref='eventteams')


class Team(Base):
    __tablename__ = 'teams'

    id = sa.Column(sa.Integer, primary_key=True)
    eventteams = sa.orm.relationship(EventTeam, backref='team')
    events = association_proxy('eventteams', 'event')


print Team.events.contains(Event())
