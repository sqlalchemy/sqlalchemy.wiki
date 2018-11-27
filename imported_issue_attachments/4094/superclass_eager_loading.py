from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.engine import create_engine
from sqlalchemy import orm
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.schema import Column, ForeignKey, ForeignKeyConstraint
from sqlalchemy.types import Integer, String

Base = declarative_base()

# Model set up (I hope) according recommendations from Mike
# Message-ID: <CA+RjkXH0ccx7tdo_n9=s_KODs9YNPwsU84LXhXL2tUJpQysQ3g@mail.gmail.com>
# See also https://bitbucket.org/zzzeek/sqlalchemy/issues/4078


class A(Base):
    
    __tablename__ = 'a'
    
    id = Column(Integer, primary_key=True)
    a_members  = relationship('AMember',
        backref='a',
        cascade='all, delete-orphan',
        passive_deletes=True, order_by='AMember.a_member_id')
    

class AMember(Base):

    __tablename__ = 'a_members'

    a_id = Column(Integer, ForeignKey('a.id'), primary_key=True)
    a_member_id = Column(Integer, primary_key=True)


class B(Base):

    __tablename__ = 'b'

    __mapper_args__ = {
        'polymorphic_on': 'type',
        'polymorphic_identity': 0
    }

    __table_args__ = (
        ForeignKeyConstraint(('a_id', 'a_member_id'),
            ('a_members.a_id',
             'a_members.a_member_id')),
        )

    id = Column(Integer, primary_key=True)
    type = Column(String)
    
    a_id = Column(Integer, ForeignKey('a.id'), nullable=False)
    a_member_id = Column(Integer)

    a = relationship('A',
                             foreign_keys='B.a_id',
                             viewonly=True)
    a_member = relationship('AMember',
                                 foreign_keys='[B.a_id, B.a_member_id]',
                                 viewonly=True)


class BSub1(B):
    
    __mapper_args__ = {
        'polymorphic_identity': 'bsub1'
    }
    
    a_member = relationship('AMember',
                                foreign_keys='[B.a_id, B.a_member_id]')


engine = create_engine('sqlite://', echo=False)
Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine, autoflush=False)


session = Session()

am1 = AMember(a_member_id=1)
a1 = A(a_members=[am1])

session.add(a1)
session.commit()
               
bsub1 = BSub1(a_member=am1)
session.add(bsub1)
session.commit()
session.close()

session = Session()

# Querying subclass (working)
b1 = (
    session.query(BSub1)
        .options(
            orm.joinedload('a'),
            orm.joinedload('a_member'))
        .first())

session.close()

print(b1.a)
print(b1.a_member)

session = Session()

# Querying superclass (a eager loading works, a_member eager loading doesn't)
b1 = (
    session.query(B)
        .options(
            orm.joinedload('a'),
            orm.joinedload('a_member'))
        .first())

session.close()

print(b1.a)
print(b1.a_member)
