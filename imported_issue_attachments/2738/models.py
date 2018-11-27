from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql.expression import func
from sqlalchemy.orm import sessionmaker, relationship, backref
from sqlalchemy import Column, Integer, String, ForeignKey

engine = create_engine('sqlite:///:memory:', echo=True)
Base = declarative_base()
Session = sessionmaker(bind=engine)
session = Session()

class User(Base):
    type = Column('type', String(50))
    __tablename__ = 'user'
    __mapper_args__ = {'polymorphic_on': type}
    id = Column(Integer, primary_key=True)

class DerivedUser(User):
    __mapper_args__ = {'polymorphic_identity': 'deriveduser'}
    __tablename__ = 'deriveduser'
    id = Column(Integer, ForeignKey('user.id'), primary_key=True)

    preference1_id = Column(Integer, ForeignKey('group.id', use_alter=True, name='fk_deriveduser_preference1'))
    preference1 = relationship("Group", uselist=False, foreign_keys=[preference1_id])
    preference2_id = Column(Integer, ForeignKey('group.id', use_alter=True, name='fk_deriveduser_preference2'))
    preference2 = relationship("Group", uselist=False, foreign_keys=[preference2_id])
    preference3_id = Column(Integer, ForeignKey('group.id', use_alter=True, name='fk_deriveduser_preference3'))
    preference3 = relationship("Group", uselist=False, foreign_keys=[preference3_id])

    group_id = Column(Integer, ForeignKey('group.id'))

class Group(Base):
    __tablename__ = "group"
    id = Column(Integer, primary_key=True)

    derived_users = relationship('DerivedUser', backref='group', lazy='dynamic', foreign_keys=[DerivedUser.group_id])

sq = session.query(DerivedUser, func.count('*').label('deriveduser_count')).group_by(DerivedUser.group_id).subquery()
print session.query(Group).join(sq)

