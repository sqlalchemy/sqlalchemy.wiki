#!/usr/bin/env python

from sqlalchemy import *
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.ext.declarative import declarative_base


metadata = MetaData()
Base = declarative_base(metadata=metadata)


class Key(Base):

    __tablename__ = 'keys'
    __table_args__ = (
        ForeignKeyConstraint(['op_cert_id'], ['certificates.id'], use_alter=True, name='fk_key_op_cert_id'),
        {},
    )

    id = Column(Integer, primary_key=True)
    op_cert_id = Column(Integer)
    op_cert = relationship('Certificate', primaryjoin='Key.op_cert_id==Certificate.id')


class Certificate(Base):

    __tablename__ = 'certificates'

    id = Column(Integer, primary_key=True)
    key_id = Column(Integer, ForeignKey('keys.id'))
    key = relationship('Key', primaryjoin='Certificate.key_id==Key.id')


# fails with postgresql engine:
engine = create_engine('postgresql://ra@localhost/test-ra')  # insert your db/user
# but works fine with sqlite engine:
#engine = create_engine('sqlite:///:memory:', echo=False)
Session = sessionmaker(bind=engine)
metadata.create_all(engine)
db = Session()

def test():
    key1 = Key()
    cert1 = Certificate(key=key1)
    key2 = Key(op_cert=cert1)
    cert2 = Certificate(key=key2)
    db.add(cert1)
    db.add(cert2)
    db.commit()
    db.delete(cert2)
    db.delete(key2)
    db.delete(cert1)
    db.delete(key1)
    db.commit()

# does not always fail, so wrapped to cycle
while True:
    print '.',
    test()
