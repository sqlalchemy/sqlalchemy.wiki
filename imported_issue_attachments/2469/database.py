#!/usr/bin/env python2.7
# -*- coding: UTF-8 -*-


# File:         database.py
# Version:
# Author:       Brian Macauley
# Email:        brian.macauley@genband.com
# Description:  classes/functions to access data in EQDB and Oracle EBS


# import libs


import cx_Oracle
import config
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column
from sqlalchemy.dialects.oracle import VARCHAR2, TIMESTAMP, CLOB, NUMBER
from sqlalchemy.orm import sessionmaker
from sqlalchemy.types import TypeDecorator, CHAR
import uuid
from sqlalchemy.sql import text
from datetime import datetime
import base64
import eqdb.log as log
import StringIO
import zipfile

# define global variables
#engine = create_engine('oracle+cx_oracle://scott:tiger@tnsname')

# create an Engine, which the Session will use for connection
# resources
engine = create_engine('oracle+cx_oracle://'
                + config.eqdb['user'] + ':' + config.eqdb['pwd'] + '@' + config.eqdb['address'],  echo=True)

# create a configured "Session" class
Session = sessionmaker(bind=engine)

# create a Session
session = Session()


Base = declarative_base()
# define classes


class UUID(TypeDecorator):
    """ Custom UUID type to generate uuid's for id columns"""
    impl = CHAR

    def __init__(self):
        self.impl.length = 36
        TypeDecorator.__init__(self, length=self.impl.length)

    def process_bind_param(self, value, dialect=None):
        if value and isinstance(value, uuid.UUID):

            return str(value)
        elif value and not isinstance(value, uuid.UUID):
            raise ValueError('value {0} is not a valid uuid.UUID'.format(value))
        else:
            return None

    def process_result_value(self, value, dialect=None):
        if value:
            return uuid.UUID(value)
        else:
            return None

    def is_mutable(self):
        return False


class EQDBQuoteBOM(Base):
    """ """
    __tablename__ = 'EQDB_QUOTEBOM2'

    id = Column(UUID(), primary_key=True, default=uuid.uuid4)
    message_id = Column(VARCHAR2(36))
    opportunity_id = Column(VARCHAR2(20))
    quote_id = Column(VARCHAR2(20))
    sender = Column(VARCHAR2(11))
    username = Column(VARCHAR2(50))
    date_received = Column(TIMESTAMP)
    date_uploaded = Column(TIMESTAMP)
    is_uploaded = Column(NUMBER(1))
    quote_bom_name = Column(VARCHAR2(256))
    quote_bom_xml = Column(CLOB)
    quote_bom_cpq_name = Column(VARCHAR2(256))
    quote_bom_cpq_xml = Column(CLOB)

    def new(self, quote_bom_name, quote_bom_xml):

        self.message_id = ''
        self.opportunity_id = ''
        self.quote_id = ''
        self.sender = ''
        self.username = ''
        self.date_received = datetime.utcnow()
        self.date_uploaded = None
        self.is_uploaded = 0
        self.quote_bom_name = quote_bom_name
        self.quote_bom_xml = quote_bom_xml
        self.quote_bom_cpq_name = ''
        self.quote_bom_cpq_xml = ''

        session.add(self)
        session.commit()

        return

    # def __repr__(self):
    #     return '<EQDBQuoteBOM('%s','%s', '%s')>'.format(self.name, self.fullname, self.password)

    def load(self, key):

        pass

    def update_all(self,):
        pass


# define functions

def get_product_category(part_number):
    """ get product category for a part number from Oracle EBS"""

    conn = engine.connect()

    # get product category from Oracle EBS
    sql = text(""" select ( select decode ( mc.segment3
                   , 'Unknown'
                   , NULL
                   , mc.segment3 )      -- product only
           from apps.mtl_item_categories mic
              , apps.mtl_category_sets mcs
              , apps.mtl_categories mc
          where mic.inventory_item_id = msib.inventory_item_id
            and mic.organization_id = msib.organization_id
            and mic.category_set_id = mcs.category_set_id
            and mic.category_id = mc.category_id
            and upper ( mcs.category_set_name ) = 'PRODUCT FAMILY' ) category_crm
                            -- msib.description item_description,
                            -- msib.inventory_item_status_code item_status,
                            -- msib.primary_uom_code primary_uom,
                            -- (select mc.segment3||'.'||mc.segment4
      from apps.mtl_system_items_b msib
         , apps.org_organization_definitions ood
                            -- msib.segment1=EQDB_QUOTEBOM.LINE_ITEM_NAME and
     where msib.segment1 = :part_number
       and msib.organization_id = ood.organization_id
       and ood.organization_code = 'MST'""")

    row = conn.execute(sql, {'part_number': part_number}).fetchone()

    product = row[0]

    if product == None:
        product = 'CS2000'

    return product



def update_clob(oid, xml):
    """ """

    logger.debug('xml: {0}'.format(xml))

    base64_xml = base64.b64encode(xml)

    #logger.debug('base64_xml: {0}'.format(base64_xml))

    try:
        eqdb_conn = cx_Oracle.connect('{0}/{1}@{2}'.format(config.eqdb['user'],
                                                                config.eqdb['pwd'],
                                                                config.eqdb['address']))

        cursor = eqdb_conn.cursor()

        cursor.execute("""UPDATE EQDB_QUOTEBOM2
                        SET quote_bom_cpq_xml=:quote_bom_cpq_xml
                        WHERE EQDB_QUOTEBOM2.id=:EQDB_QUOTEBOM2_id""",
                        {'EQDB_QUOTEBOM2_id': str(oid), 'quote_bom_cpq_xml': base64_xml})
        eqdb_conn.commit()
        cursor.close()
        eqdb_conn.close()

    except cx_Oracle.DatabaseError, exc:
            logger.error("Oracle error: {0}".format(exc))

    return


