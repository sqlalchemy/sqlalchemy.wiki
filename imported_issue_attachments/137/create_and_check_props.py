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
	Column('info_fk_one', Integer, ForeignKey(info_table.c.pk), nullable=False),
	Column('info_fk_two', Integer, ForeignKey(info_table.c.pk), nullable=False),
	Column('rel_data', String))

info_table.create()
rel_table.create()

info_table.insert().execute(
	{'pk':1, 'info':'pk_1_data'},
	{'pk':2, 'info':'pk_2_data'},
	{'pk':3, 'info':'pk_3_data'})

# Create the classes to integrate the mappers with:
class Information(object):
	pass

class Relationship(object):
	pass

# Create the basic mappers, with no frills or modifications
Information.mapper = mapper(Information, info_table)
Relationship.mapper = mapper(Relationship, rel_table)

# Add the necessary properties
Relationship.mapper.add_property('info_one', relation(Information.mapper,
 primaryjoin=rel_table.c.info_fk_one == info_table.c.pk))
Relationship.mapper.add_property('info_two', relation(Information.mapper,
 primaryjoin=rel_table.c.info_fk_two == info_table.c.pk))

objectstore.get_session().commit()

rel = Relationship()
rel.pk = 1
rel.info_fk_one = 1
rel.info_fk_two = 3
rel.rel_data = "1:1-3"

objectstore.get_session().commit()

# This validates the current behavior.  Remove the next three lines to test
# for the expected behavior.
assert rel.info_one == None
assert rel.info_two == None

objectstore.get_session().refresh(rel)

assert rel.info_one.info == 'pk_1_data'
assert rel.info_two.info == 'pk_3_data'

print "Finished"
