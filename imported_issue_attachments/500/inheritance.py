from sqlalchemy import *

db = create_engine('sqlite://')

metadata = BoundMetaData(db)

users = Table('xusers', metadata,
    Column('user_id', Integer, primary_key=True),
    Column('name', String(40)),
)
users.create()
emails = Table('xemails', metadata,
    Column('email_id', Integer, primary_key=True),
    Column('address', String),
    Column('user_id', Integer, ForeignKey('xusers.user_id')),
)
emails.create()

companymail = Table('xcompany', metadata,
    Column('company_id', Integer, primary_key=True),
    Column('company', String),
    Column('company_email', Integer, ForeignKey('xemails.email_id'))
)
companymail.create()

# These are the empty classes that will become our data classes
class User(object):
    pass
class Email(object):
    pass
class Companymail(Email):
    pass

emailmapper = mapper(Email, emails)
usermapper = mapper(User, users, properties = {'email': relation(emailmapper, backref='user')})
# The inhertiance here causes problems below
companymapper = mapper(Companymail, companymail, inherits=emailmapper)

session = create_session()

fred = User()
fred.name = "Fred"
session.save(fred)

frank = User()
frank.name = "Frank"
session.save(frank)

paul = User()
paul.name = "Paul"
session.save(paul)

c = Companymail()
c.address = "a@foo"
c.user = fred    # <--------- This works for new instances
c.company = "Acme, Inc."

session.save(c)
session.flush()


session = create_session()
c = session.query(Email).get_by(address='a@foo')  # <-- Not using inheritance
newuser = session.query(User).get_by(name="Paul")
c.user = newuser  # <------------- changing relation: This works
session.flush()


session = create_session()
c = session.query(Companymail).get_by(address='a@foo')  # <--- using inheritance
print c.company, c.address, c.user.name
newuser = session.query(User).get_by(name="Frank")
c.user = newuser  # <-------- changing relation: this bombs out
session.flush()
