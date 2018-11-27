#                             -*- Mode: Python -*- 
#                             -*- coding: UTF-8 -*-
# sqla_concrete_inh_test.py
# Copyright © 2011 Institut de Recherche en Immunovirologie et Cancérologie
# Author           : Jean-Philippe Laverdure
# Created On       : Fri Oct 28 10:43:20 2011
# 

import sqlalchemy, hashlib
from sqlalchemy import create_engine
from sqlalchemy import Table, Column, Integer, BigInteger, String, MetaData, ForeignKey, Boolean, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base, AbstractConcreteBase, ConcreteBase
from sqlalchemy.ext.associationproxy import association_proxy
from sqlalchemy.orm import sessionmaker, scoped_session, relationship, backref, class_mapper

#from history_meta import VersionedMeta, VersionedListener, _history_mapper

engine = create_engine('sqlite:///:memory:', echo=True)
Base = declarative_base(bind=engine)

class Mixin(object):
    id = Column(Integer, primary_key=True)


## class Node(AbstractConcreteBase, Base):
##     pass


class Node(ConcreteBase, Base, Mixin):
    __tablename__ = 'node'
    __mapper_args__ = {'polymorphic_identity':'node', 'concrete':True}
    
    
class Sample(Node, Mixin):
    __tablename__ = 'sample'
    __mapper_args__ = {'polymorphic_identity':'sample', 'concrete':True}


class DNA(Sample, Mixin):
    __tablename__ = 'dna'
    __mapper_args__ = {'polymorphic_identity':'dna', 'concrete':True}
    
    token = Column(String(128), nullable=False)
    qty = Column(Integer, nullable=False)
    comments = Column(String(256))
    
    def __init__(self, token, qty, comments=None):
        self.token = token
        self.qty = qty
        self.comments = comments

    def __repr__(self):
        return """<Sample(%s, %s, Qty: %s)>""" % (self.id, self.token, self.qty)


class RNA(Sample, Mixin):
    __tablename__ = 'rna'
    __mapper_args__ = {'polymorphic_identity':'rna', 'concrete':True}
    
    token = Column(String(128), nullable=False)
    qty = Column(Integer, nullable=False)
    comments = Column(String(256))
    
    def __init__(self, token, qty, comments=None):
        self.token = token
        self.qty = qty
        self.comments = comments

    def __repr__(self):
        return """<RNA(%s, %s, Qty: %s)>""" % (self.id, self.token, self.qty)


Base.metadata.create_all()
DBSession = scoped_session(sessionmaker(bind=engine))
session = DBSession()

dna = DNA('DNA1', 30)
session.add(dna)
dna = DNA('DNA2', 40)
session.add(dna)
rna = RNA('RNA1', 45)
session.add(rna)

session.add(Sample())

session.commit()

print 'Nodes:'
for s in session.query(Node).all():
    print s

print 'Samples:'
for s in session.query(Sample).all():
    print s
