import sys
from sqlalchemy import *

engine = create_engine('sqlite', {'filename':':memory:'}, echo=True,
 echo_uow=True)
objectstore.LOG = True

info_table = Table('infos', engine,
	Column('pk', Integer, primary_key=True),
	Column('info', String))

rel_table = Table('rels', engine,
	Column('pk', Integer, primary_key=True),
	Column('info_fk_one', Integer, ForeignKey(info_table.c.pk)),
	Column('info_fk_two', Integer, ForeignKey(info_table.c.pk)),
	Column('rel_data', String))

info_table.create()
rel_table.create()

info_table.insert().execute(
	{'pk':1, 'info':'pk_1_data'},
	{'pk':2, 'info':'pk_2_data'},
	{'pk':3, 'info':'pk_3_data'})

rel_table.insert().execute(
	{'pk':1, 'info_fk_one':1, 'info_fk_two':3, 'rel_data':'1-1:3'},
	{'pk':2, 'info_fk_one':2, 'info_fk_two':4, 'rel_data':'2-2:4'},
	{'pk':3, 'info_fk_one':3, 'info_fk_two':5, 'rel_data':'3-3:5'})

# Create the classes to integrate the mappers with:
class Information(object):
	pass

class Relationship(object):
	pass

# Create the basic mappers, with no frills or modifications
Information.mapper = mapper(Information, info_table)
Relationship.mapper = mapper(Relationship, rel_table)

Info2 = info_table.alias()
# Add the necessary properties
Relationship.mapper.add_property('info_one', relation(Information.mapper,
 primaryjoin=rel_table.c.info_fk_one == info_table.c.pk))
Relationship.mapper.add_property('info_two', relation(Information.mapper,
 primaryjoin=rel_table.c.info_fk_two == info_table.c.pk))
Information.mapper.add_property('rels',
 relation(Relationship.mapper, primaryjoin=
 	or_(Relationship.c.info_fk_one==Information.c.pk,
		Relationship.c.info_fk_two==Info2.c.pk)))

objectstore.get_session().commit()

print
print
print 'Begin Test'
print
print

info = Information.mapper.get(3)
assert info.rels[0].rel_data == u'1-1:3'
assert info.rels[1].rel_data == u'3-3:5'

rel = Relationship.mapper.get(1)
assert info.rels[0] == rel

# Outputs: [u'1-1:3', u'3-3:5']
print [i.rel_data for i in info.rels]

# This removes the referense to Info(3) from Rel(1)
rel.info_two = None
objectstore.get_session().commit()

objectstore.refresh(info)

# Outputs: [u'3-3:5']
print [i.rel_data for i in info.rels]

print "Finished"
