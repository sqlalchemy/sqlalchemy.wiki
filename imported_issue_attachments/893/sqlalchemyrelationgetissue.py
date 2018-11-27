from sqlalchemy import *
from sqlalchemy.orm import *

metadata = MetaData()

users = Table('users', metadata,
    Column('user_id', Integer, primary_key=True),
    Column('username', Unicode, nullable=False)
)

mail = Table('mail', metadata,
    Column('mail_id', Integer, primary_key=True),
    Column('user_id', Integer, ForeignKey('users.user_id'), nullable=False),
    Column('message', Unicode, nullable=False)
)

class User(object):
    def __init__(self, username):
        self.username = username

class Mail(object):
    def __init__(self, user, message):
        self.user = user
        self.message = message

engine = create_engine('sqlite:///', echo=True)
metadata.create_all(engine)
Session = scoped_session(sessionmaker(autoflush=True, transactional=True, bind=engine))
mapper = Session.mapper

mapper(User, users)

mapper(Mail, mail, properties={
    'user': relation(User, backref=backref('mail', lazy='dynamic'))
})

def part1():
    sess = Session()
    bob = User(u'Bob')
    sess.save(bob)
    fred = User(u'Fred')
    sess.save(fred)
    freds_mail = Mail(fred, u'Hi, Fred!')
    sess.save(freds_mail)
    sess.flush()
    sess.commit()
    Session.close()
    return freds_mail.mail_id

def part2(freds_mail_id):
    sess = Session()
    bob = sess.query(User).filter_by(username=u'Bob').one()
    # Uncomment the following line and behavior will change
    #unused = sess.query(Mail).get(freds_mail_id)
    bobs_mail = bob.mail.get(freds_mail_id)
    assert bobs_mail is None, "That mail ID doesn't belong to Bob!"

part2(part1())