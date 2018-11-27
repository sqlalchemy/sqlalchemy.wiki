from sqlalchemy import *

uri = 'mssql://(local)\SQLEXPRESS/satest'
metadata = MetaData()
metadata.bind=uri

def cleanup():
	if metadata.bind.has_table('Users'): metadata.bind.execute('drop table Users')
	if metadata.bind.has_table('Groups'): metadata.bind.execute('drop table Groups')

cleanup()

group_table = Table('Groups', metadata,
	Column('id', Integer, primary_key=True),
	)
user_table = Table('Users', metadata,
	Column('id', Integer, primary_key=True),
	Column('group_id', Integer, ForeignKey('Groups.id')),
	)

group_table.create()
user_table.create()

del metadata
metadata = MetaData()
metadata.bind = uri

group_table = Table('groups', metadata, autoload=True)
user_table = Table('users', metadata, autoload=True)

constraints = user_table.constraints
foreign_constraints = filter(lambda c: isinstance(c, ForeignKeyConstraint), constraints)

constraint = foreign_constraints[0]
fk = iter(constraint.elements).next()
assert fk.references(group_table), "%s doesn't reference %s" % (fk, group_table)

cleanup()