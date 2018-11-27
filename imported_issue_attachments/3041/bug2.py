import logging
logging.basicConfig(level=logging.DEBUG)
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)
log = logging.getLogger(__name__)

from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.ext.declarative import declarative_base

#Bug at https://github.com/zzzeek/sqlalchemy/blob/rel_0_9_4/lib/sqlalchemy/orm/persistence.py#L606

Base = declarative_base()

class Parent(Base):
    __tablename__ = 'bug_parent'

    _discriminator = Column('discriminator', String(50))
    __mapper_args__ = {'polymorphic_on': _discriminator}

    id = Column('id', Integer, primary_key=True)
    parent_attr = Column(Integer)

class ChildA(Parent):
    __tablename__ = 'bug_child_a'
    __mapper_args__ = {'polymorphic_identity': 'child_a'}


    id = Column('id', Integer, primary_key=True)
    parent_id = Column(ForeignKey('bug_parent.id'), nullable=False, unique=True)

    child_attr = Column(Integer)

    @validates('id')
    def validate_pk(self, key, value):
        log.debug("Validating %s.%s=%r", type(self).__name__, key, value)
        return value

class ChildB(Parent):
    __tablename__ = 'bug_child_b'
    __mapper_args__ = {'polymorphic_identity': 'child_b'}

    child_extra_id = Column('id', Integer, primary_key=True)

    parent_id = Column(ForeignKey('bug_parent.id'), nullable=False, unique=True)

    child_attr = Column(Integer)

    @validates('child_extra_id')
    def validate_pk(self, key, value):
        log.debug("Validating %s.%s=%r", type(self).__name__, key, value)
        return value

class ChildC(Parent):
    __tablename__ = 'bug_child_c'
    __mapper_args__ = {'polymorphic_identity': 'child_c'}

    some_primary_key = Column(Integer, primary_key=True)

    child_extra_id = Column('id', Integer)

    parent_id = Column(ForeignKey('bug_parent.id'), nullable=False, unique=True)

    child_attr = Column(Integer)

    @validates('child_extra_id')
    def validate_pk(self, key, value):
        log.debug("Validating %s.%s=%r", type(self).__name__, key, value)
        return value

engine = create_engine('sqlite://')
session_maker = sessionmaker(bind=engine)

Parent.__table__.create(bind=engine)
ChildA.__table__.create(bind=engine)
ChildB.__table__.create(bind=engine)
ChildC.__table__.create(bind=engine)

db_session = session_maker()

ca = ChildA(parent_attr=100, child_attr=200)
cb = ChildB(parent_attr=300, child_attr=400)
cc = ChildC(parent_attr=500, child_attr=600)

print
print

log.info("The following SQL should not be setting bug_child_a.id (incorrect)")
db_session.add(ca)
db_session.flush()

print
print

log.info("The following SQL does not set bug_child_b.id (debatably correct)")
db_session.add(cb)
db_session.flush()

print
print

log.info("The following SQL sets bug_child_c.id to None (correct)")
db_session.add(cc)
db_session.flush()

print
print

db_session.commit()

print "Testing objects"

ca = db_session.query(ChildA).filter_by(parent_attr=100).one()
cb = db_session.query(ChildB).filter_by(parent_attr=300).one()
cc = db_session.query(ChildC).filter_by(parent_attr=500).one()

def verbose_dump(obj):
    print {str(getattr(type(obj), k)): v.value for k, v in inspect(obj).attrs.items() }

verbose_dump(ca)
verbose_dump(cb)
verbose_dump(cc)

assert cc.child_extra_id == None, "SQLA set bug_child_c.id to a non-null value"
assert cb.child_extra_id == None, "SQLA set bug_child_b.id to a non-null value"
assert ca.id == None, "SQLA set bug_child_a.id to a non-null value"
