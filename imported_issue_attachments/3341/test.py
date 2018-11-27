#! /usr/bin/env python

from sqlalchemy import (create_engine, Column, Integer, String, Sequence,
                        ForeignKey, CheckConstraint)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.sql import or_, null

engine = create_engine('sqlite://', echo=True)
Session = sessionmaker(bind=engine)
session = Session()

Base = declarative_base()

class Interface(Base):

    __tablename__ = 'iface'

    id = Column(Integer, Sequence('iface_id_seq'), primary_key=True)

    interface_type = Column(String(32), nullable=False)

    __mapper_args__ = {'polymorphic_on': interface_type}


class VlanInterface(Interface):
    parent_id = Column(ForeignKey(Interface.id, name='iface_parent_fk'))

    __mapper_args__ = {'polymorphic_identity': 'vlan'}
    __extra_table_args__ = (CheckConstraint(or_(parent_id != null(),
                                                Interface.interface_type != 'vlan'),
                                            name='iface_vlan_ck'),)


Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)
