from sqlalchemy import *
import sys

_engine = create_engine("postgres://issueapp:5phelpdesk@localhost/issuetracker")
meta = MetaData()
#meta.connect(_engine)
session = create_session(bind_to=_engine)


answer_table = Table('answer', meta, 
		Column('id', Integer, primary_key=True), 
		Column('label', String(80), default=None), 
        Column('fromquestion_id', Integer, ForeignKey('question.id'), default=None), 
        Column('toquestion_id', Integer, ForeignKey('question.id'), default=None)
)

provider_table = Table('provider', meta, 
        Column('id', Integer, primary_key=True), 
        Column('firstquestion_id', Integer, ForeignKey('question.id'), default=None)
)

provider_service_table = Table('provider_service', meta, 
        Column('id', Integer, primary_key=True), 
        Column('name', String(80), default=''), 
        Column('provider_id', Integer, ForeignKey('provider.id'))
)

question_table = Table('question', meta, 
        Column('id', Integer, primary_key=True), 
        Column('provider_id', Integer, ForeignKey('provider.id'), default=None), 
        Column('provider_service_id', Integer, ForeignKey('provider_service.id'), default=None), 
        Column('description', String(250))
)

class Answer(object):
	pass

class Provider(object):
	pass

class ProviderService(object):
	pass

class Question(object):
	pass

mapper (Answer, answer_table)
mapper (Provider, provider_table)
mapper (ProviderService, provider_service_table)
mapper (Question, question_table)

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
session.save(q)
session.flush()