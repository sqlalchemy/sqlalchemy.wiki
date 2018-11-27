from sqlalchemy import *
from sqlalchemy.ext.activemapper import *
import sys


_engine = create_engine("postgres://****:****@localhost/issuetracker")
metadata.connect(_engine)


class Answer(ActiveMapper):
    class mapping:
        __table__ = 'answer'
        id = column(Integer, primary_key=True)
        label = column(String(80), default=None)
        fromquestion_id = column(Integer, foreign_key='question.id', default=None)
        toquestion_id = column(Integer, foreign_key='question.id', default=None)

class Provider(ActiveMapper):
    class mapping:
        __table__ = 'provider'
        id = column(Integer, primary_key=True)
        firstquestion_id = column(Integer, foreign_key='question.id', default=None)

class ProviderService(ActiveMapper):
    class mapping:
        __table__ = 'provider_service'
        id = column(Integer, primary_key=True)
        name = column(String(80), default='')
        provider_id = column(Integer, foreign_key='provider.id')

class Question(ActiveMapper):
    class mapping:
        __table__ = 'question'
        id = column(Integer, primary_key=True)
        provider_id = column(Integer, foreign_key='provider.id', default=None)
        provider_service_id = column(Integer, foreign_key='provider_service.id', default=None)
        description = column(String(250))
        wikilink = column(String(80))


class_mapper(Answer).add_property('fromquestion', relation(Question, primaryjoin=Answer.c.fromquestion_id==Question.c.id, uselist=False))
class_mapper(Answer).add_property('toquestion', relation(Question, primaryjoin=Answer.c.toquestion_id==Question.c.id, uselist=False))

class_mapper(Provider).add_property('firstquestion', relation(Question, primaryjoin=Provider.c.firstquestion_id==Question.c.id, uselist=False))
class_mapper(Provider).add_property('questions', relation(Question, primaryjoin=Provider.c.id==Question.c.provider_id))
class_mapper(Provider).add_property('providerservices', relation(ProviderService))

class_mapper(Question).add_property('provider', relation(Provider, primaryjoin=Question.c.provider_id==Provider.c.id, uselist=False))
class_mapper(Question).add_property('providerservice', relation(ProviderService, uselist=False))
class_mapper(Question).add_property('answers', relation(Answer, primaryjoin=Question.c.id==Answer.c.fromquestion_id))

import logging
logging.getLogger('sqlalchemy').setLevel(logging.DEBUG)
logging.getLogger('sqlalchemy').addHandler(logging.FileHandler("c:\\temp\\sqalog.txt","w"))

q = Question(description="testtest")
q.flush()