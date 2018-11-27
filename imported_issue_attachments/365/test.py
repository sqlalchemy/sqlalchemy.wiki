from sqlalchemy import *
import sys

_engine = create_engine("postgres://****:****@localhost/issuetracker")
meta = MetaData()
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
        Column('provider_id', Integer, ForeignKey('provider.id', name='pidfkey', use_alter=True), default=None), 
        Column('provider_service_id', Integer, ForeignKey('provider_service.id', name="psidfkey", use_alter=True), default=None), 
        Column('issue_id', Integer, ForeignKey('issue.id', name="issidfkey", use_alter=True), default=None), 
        Column('description', String(250))
)

issue_table = Table('issue', meta, 
    Column('id', Integer, primary_key=True), 
    Column('name', String, default=''), 
    Column('description', String, default=''), 
    Column('provider_service_id', Integer, ForeignKey('provider_service.id')), 
    Column('active', Boolean, default=True), 
    Column('firstquestion_id', Integer, ForeignKey('question.id'), default=None), 
    Column('external_id', String(50), default=None)
)


class Answer(object):
	pass

class Provider(object):
	pass

class ProviderService(object):
	pass

class Question(object):
	pass

class Issue(object):
    pass

mapper (Answer, answer_table)
mapper (Provider, provider_table)
mapper (ProviderService, provider_service_table)
mapper (Question, question_table)
mapper (Issue, issue_table)

class_mapper(Answer).add_property('fromquestion', relation(Question, primaryjoin=Answer.c.fromquestion_id==Question.c.id, uselist=False))
class_mapper(Answer).add_property('toquestion', relation(Question, primaryjoin=Answer.c.toquestion_id==Question.c.id, uselist=False))

class_mapper(Provider).add_property('firstquestion', relation(Question, primaryjoin=Provider.c.firstquestion_id==Question.c.id, uselist=False))
class_mapper(Provider).add_property('questions', relation(Question, primaryjoin=Provider.c.id==Question.c.provider_id))
class_mapper(Provider).add_property('providerservices', relation(ProviderService))

class_mapper(ProviderService).add_property('issues', relation(Issue))
class_mapper(ProviderService).add_property('provider', relation(Provider))

class_mapper(Question).add_property('provider', relation(Provider, primaryjoin=Question.c.provider_id==Provider.c.id, uselist=False))
class_mapper(Question).add_property('providerservice', relation(ProviderService, uselist=False))
class_mapper(Question).add_property('answers', relation(Answer, primaryjoin=Question.c.id==Answer.c.fromquestion_id))
class_mapper(Question).add_property('issue', relation(Issue, primaryjoin=Question.c.issue_id==Issue.c.id, uselist=False))

class_mapper(Issue).add_property('providerservice', relation(ProviderService, uselist=False))
class_mapper(Issue).add_property('firstquestion',relation(Question, primaryjoin=Issue.c.firstquestion_id==Question.c.id, uselist=False))


import logging
logging.getLogger('sqlalchemy').setLevel(logging.DEBUG)
logging.getLogger('sqlalchemy').addHandler(logging.FileHandler("c:\\temp\\sqalog.txt","w"))


q = Question(description = "testtest")

session.save(q)
session.flush()