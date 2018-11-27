import logging

#from sqlalchemy import Column, Integer, String, Enum, TEXT, ForeignKey, Table, join, DateTime, create_engine
#from sqlalchemy.orm import relationship, column_property

doStandalone = True		# if True, will empty and repopulate tables and data, otherwise, use production
doSQLite = True		# if True, use SQLite instead of production database

logger=logging.getLogger('sqlalchemy.engine')
logging.basicConfig()

if not doStandalone:	# production data
	from plumber.db.Users import User, XXXUser
	from plumber.db.Sessions import makeSession
	TestClasses = [User, XXXUser]
else:	#explicitly create some classes for testing purposes
	doSchema = False	# set True to use 2-db schema like production data does
	from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Table, join 
	from sqlalchemy.ext.declarative import declarative_base
	from sqlalchemy.orm import sessionmaker, Session, relationship, column_property
	
	Base = declarative_base()
	
	kwargs = {'schema': "plumber"} if doSchema else {}
	users = Table(u'users', Base.metadata,
		Column(u'id', Integer, primary_key=True, nullable=False),
		Column(u'username', String(20)),
		Column(u'firstname', String(30)),
		Column(u'lastname', String(30)),
		Column(u'department_id', Integer)
		,**kwargs
		)

	fk = 'users.id' if not doSchema else 'plumber.users.id'
	userlinks = Table('users_links', Base.metadata,
			Column("user_id", Integer, ForeignKey(fk), primary_key=True ),
			Column("teamNum", Integer)
		)

	class AbstractUser(Base):
		#simple access via Users, no relation to links, works fine
		__table__ = users
		
	class AbstractChild(AbstractUser):
		#subclassing simple case works fine
		pass
		
	class AbstractLink(Base):
		__table__ = userlinks

	#UMerge_join will be our relationship for __table__, below
	UMerge_join = join(users, userlinks, isouter=True)	#also fails when isouter=False

	class AbstractMerge(Base):
		#this, a direct usage of UMerge_join, will work
		__table__ = UMerge_join
		id = column_property(users.c.id, userlinks.c.user_id)
		#department = relationship("Department")
		
	
	class User(AbstractMerge):
		#this, a subclass of the UMerge_join, will fail later!
		pass
		
	if doSQLite:
		engine = create_engine('sqlite:///:memory:')
	else:
		from plumber.db.Config import defaultDBHost
		engine = create_engine("mysql://Plumber:plumperfect@%s/%s" % (defaultDBHost(), 'plumber_bug'))

	Base.metadata.drop_all(bind=engine)
	Base.metadata.create_all(bind=engine)
		
	sm = sessionmaker(bind=engine)
	def makeSession(suffix3):
		return sm()
	
	TestClasses = [AbstractUser, AbstractChild, AbstractMerge, User]


sess=makeSession('dz1')		# parameter needed for production code

if doStandalone:	# add some data
	user = AbstractUser()
	user.username = "fflintstone"
	user.firstname = "Fred"
	user.lastname = "Flintstone"
	user.department_id = 512;	#512 is arbitrary, a number from production
	sess.add(user)
	sess.commit()
	ulink = AbstractLink()
	ulink.user_id = user.id
	sess.add(ulink)

	user = AbstractUser()
	user.username = "brubble"
	user.firstname = "Barney"
	user.lastname = "Rubble"
	user.department_id = 512;
	sess.add(user)
	sess.commit()
	ulink = AbstractLink()
	ulink.user_id = user.id
	sess.add(ulink)

	user = AbstractUser()
	user.username = "sslate"
	user.firstname = "Sam"
	user.lastname = "Slate"
	user.department_id = 512;
	sess.add(user)
	sess.commit()
	ulink = AbstractLink()
	ulink.user_id = user.id
	sess.add(ulink)

	sess.commit()
	
logger.setLevel(logging.INFO)

for testClass in TestClasses:
	print "============  ", testClass, "==========="
	query=sess.query(testClass).filter(testClass.department_id==512).order_by(testClass.id).limit(3)


	vals = {}
	for doFail in [False, True]:
		if (doFail):
			users = query.all()		# "all" will fail
		else:
			users = query.limit(999)	# this works (by avoiding "all"?)

		vals[doFail] = []
		before = []
		for u in users: # everything always fine in this part
			before.append((u.id, u.firstname))
			#print u.firstname, u.id		
		# with the test data, before should have Fred, Barney and Sam

		sess.commit()	# this expires User records in users
		print "--------------  ", len(before), " Users"

		after = []
		for u in users: 
			after.append((u.id, u.firstname))
			#print u.firstname, u.id
		# nothing should have changed, we still should have Fred, Barney and Sam
		
		print "Result:", before==after#, before, after
		if before != after:
			#but for the "User" subclassed example, Fred,Barney and Sam change to Fred,Fred,Fred
			print "!!!!!!!!!!   HORRIBLE, HORRIBLE   !!!!!!!!!!!!", testClass
			for u in before:
				print u
			for u in after:
				print u


# for failure case, these will no longer be the same as before the commit
# and all appear to be copies of the first record in the table
#Looking at the SQL, what seems to be happening is that the SELECT for these records normally includes
#   FROM plumber.users LEFT OUTER JOIN users_links ON plumber.users.id = users_links.user_id 
#
#as well as appropriate WHERE and LIMIT clauses, and a single refresh query gets executed.  However, when the "all()" is used, the initial retrieval, but on refresh there seems to be a query for each record, and they have a plain "FROM plumber.users, users_links" clause, with no WHERE/LIMIT clauses at all.  This seems to pull either the first record or all records from the table, and each object gets loaded up with wrong data.

