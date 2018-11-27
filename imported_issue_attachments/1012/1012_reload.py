from sqlalchemy import *

uri = 'mssql://sprint:sprint@localhost/sprint'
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

g_table = Table('Groups', metadata, autoload=True)
g2_table = Table('groups', metadata, autoload=True)
u_table = Table('users', metadata, autoload=True)

constraints = u_table.constraints
foreign_constraints = filter(lambda c: isinstance(c, ForeignKeyConstraint), constraints)

constraint = foreign_constraints[0]
fk = iter(constraint.elements).next()

assert len(metadata.tables) == 3
assert fk.references(g_table), "%s doesn't reference %s" % (fk, g_table)
assert not fk.references(g2_table), "%s doesn't reference %s" % (fk, g2_table)

cleanup()

