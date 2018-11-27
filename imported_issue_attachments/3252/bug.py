from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import (
    create_engine, Column, Integer, String, Enum, ForeignKey
)


Base = declarative_base()


class User(Base):
    __tablename__ = 'users'

    user_id = Column(Integer, primary_key=True)
    name = Column(String)
    role = Column('role', Enum('user', 'super'))

    __mapper_args__ = {'polymorphic_on': role, 'polymorphic_identity': 'user'}


class SuperUser(User):
    __tablename__ = 'superusers'
    __mapper_args__ = {'polymorphic_identity': "super"}

    super_id = Column(Integer, primary_key=True)
    users_user_id = Column(Integer, ForeignKey('users.user_id'))

    email = Column('email', String)


engine = create_engine('sqlite://', echo=True)
Base.metadata.create_all(engine)

session = sessionmaker(bind=engine)()

user = User()
user.name = "Bruce Wayne"
session.add(user)
session.commit()

su = SuperUser()
su.name = "Clark Kent"
su.email = "superman@yahoo.com"
session.add(su)
session.commit()

if False:

    # What works:
    session.query(SuperUser).filter_by(users_user_id=su.user_id).update(
        {'email': 'totally.not.superman@example.com'}
    )
    session.commit()

    # Or:
    # su = session.query(SuperUser).get(su.user_id)
    # su.email = 'totally.not.superman@gmail.com'
    # session.add(su)
    # session.commit()

else:

    # What doesn't work:
    session.query(SuperUser).filter_by(user_id=su.user_id).update(
        {'email': 'totally.not.superman@gmail.com'}
    )
    session.commit()
