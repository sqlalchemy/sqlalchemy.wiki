from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.ext.declarative import *

engine=create_engine('sqlite://')
metadata=MetaData(engine)
Session=sessionmaker(bind=engine,autoflush=True)
session=Session()
Base = declarative_base(metadata=metadata)

class DataObject(Base):
	__tablename__ = 'object_data'
	object_guid = Column(Integer,primary_key=True,autoincrement=True)
	object_type_name = Column(String(128),nullable=False)
	object_type_guid = Column(Integer,ForeignKey('object_data_type.object_guid',use_alter=True,name='object_type_ref'))
	__mapper_args__ = {'polymorphic_on': object_type_name,'polymorphic_identity': 'DataObject' }

class DataObjectType(DataObject):
	__tablename__ = 'object_data_type'
	type_guid = Column('object_guid',Integer,ForeignKey('object_data.object_guid'),primary_key=True)
	__mapper_args__ = {'polymorphic_identity': 'DataObjectType','inherit_condition':type_guid==DataObject.object_guid}
	name  = Column(Unicode(128),unique=True)
	def __init__(self):
		DataObject.__init__(self)

DataObject.object_type  = relation(DataObjectType,primaryjoin=DataObject.object_type_guid==DataObjectType.type_guid)

metadata.create_all()

base_meta = DataObjectType()
base_meta.name = u'DataObjectType'
other_meta = DataObjectType()
other_meta.name = u'DataObject'
session.add(base_meta)
session.add(other_meta)
session.commit()
base_meta.object_type = base_meta				# (1) DOESN'T WORK
#base_meta.object_type_guid = base_meta.object_guid		# (2) WORKS

other_meta.object_type = base_meta				# (3) WORKS ALWAYS
print "Before commit"
print "1>>>>>>>>>>base_meta.name",base_meta.name
print "2>>>>>>>>>>base_meta.object_type_guid",base_meta.object_type_guid
print "3>>>>>>>>>>base_meta.object_type",base_meta.object_type
try:
	print "4>>>>>>>>>>base_meta.object_type.name",base_meta.object_type.name
except Exception, ex:
	print "!!!!!!!",ex
print "1>>>>>>>>>>other_meta.name",other_meta.name
print "2>>>>>>>>>>other_meta.object_type_guid",other_meta.object_type_guid
print "3>>>>>>>>>>other_meta.object_type",other_meta.object_type
try:
	print "4>>>>>>>>>>other_meta.object_type.name",other_meta.object_type.name
except Exception, ex:
	print "!!!!!!!",ex
session.commit()
print "After commit"
print "1>>>>>>>>>>base_meta.name",base_meta.name
print "2>>>>>>>>>>base_meta.object_type_guid",base_meta.object_type_guid
print "3>>>>>>>>>>base_meta.object_type",base_meta.object_type
try:
	print "4>>>>>>>>>>base_meta.object_type.name",base_meta.object_type.name
except Exception, ex:
	print "!!!!!!!",ex
print "1>>>>>>>>>>other_meta.name",other_meta.name
print "2>>>>>>>>>>other_meta.object_type_guid",other_meta.object_type_guid
print "3>>>>>>>>>>other_meta.object_type",other_meta.object_type
try:
	print "4>>>>>>>>>>other_meta.object_type.name",other_meta.object_type.name
except Exception, ex:
	print "!!!!!!!",ex
