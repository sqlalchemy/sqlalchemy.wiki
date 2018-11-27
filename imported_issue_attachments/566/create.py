from sqlalchemy import *

class ClassFile(object):
	def __init__(self, classfile):
		self.classfile = classfile
	
	def __str__(self):
		return self.classfile

class Slot(object):
	def __init__(self, slot):
		self.slot = slot
	def __str__(self):
		return "%s %s" % (self.slot, self.classfiles)

def create_mappers(metadata):
	classfiles_table = Table('classfiles', metadata,
			Column('classfile_id', Integer, primary_key=True),
			Column('classfile', String, index=True, unique=True),
	)

	slots_table = Table('slots', metadata,
			Column('slot_id', Integer, primary_key=True),
			Column('slot', String),
	)
	
	classfileslots_table = Table('classfile_slots', metadata,
			Column('classfile_id', Integer, ForeignKey('classfiles.classfile_id')),
			Column('slot_id', Integer, ForeignKey('slots.slot_id'))
	)

	mapper(ClassFile, classfiles_table)
	mapper(Slot, slots_table, properties = {
			'classfiles' : relation(ClassFile, secondary=classfileslots_table, cascade='all, delete-orphan')
		}
	)

def create_tables(engine):
	metadata = BoundMetaData(engine)
	create_mappers(metadata)
	metadata.create_all()

if __name__ == "__main__":
	dns = 'sqlite://'
	print dns
	import sys
	verbose = False
	if len(sys.argv) > 1:
		verbose = True
	engine = create_engine(dns,echo=verbose)
	create_tables(engine)
	session = create_session(bind_to=engine,echo_uow=verbose)
	slot1 = Slot(1)
	slot2 = Slot(2)
	file = ClassFile('foo')
	slot1.classfiles.append(file)
	slot2.classfiles.append(file)
	session.save(slot1)
	session.save(slot2)
	session.flush()
	print slot1,slot2
	files = session.query(ClassFile).select()
	assert len(files) == 1
	session.delete(slot1)
	session.flush()
	print slot2
	files = session.query(ClassFile).select()
	assert len(files) == 1
	
