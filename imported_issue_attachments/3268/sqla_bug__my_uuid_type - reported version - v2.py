# -*- coding: UTF-8 -*-
"""
sqlalchemy bug with custom data types when doing cascaded delete.


This bug test case uses a custom data type similar to the GUID type listed in sqlalchemy docs:
    Based on tip from sqlalchemy UUID/GUID docs: Can be modified to store binary in CHAR(16) if desired:
    http://docs.sqlalchemy.org/en/rel_0_9/core/types.html#backend-agnostic-guid-type


The normal case for UUID-like types: python uses byte constants and database uses char(16).
But, when python uses a hex string for the UUID-like type and needs to convert it to bytes for database,
there seems to be a bug when doing cascaded deletes:
the delete does not convert the hex string to bytes.



When you run this file, in the working cases, the last few lines will show successful delete from order_details:

2014-12-09 18:38:49,481 INFO sqlalchemy.engine.base.Engine COMMIT
2014-12-09 18:38:49,482 INFO sqlalchemy.engine.base.Engine BEGIN (implicit)
2014-12-09 18:38:49,483 INFO sqlalchemy.engine.base.Engine SELECT orders.id AS o
rders_id, orders.order_name AS orders_order_name, orders.create_at AS orders_cre
ate_at
FROM orders
WHERE orders.id = ?
2014-12-09 18:38:49,483 INFO sqlalchemy.engine.base.Engine ('short_term_order_2'
,)
2014-12-09 18:38:49,486 INFO sqlalchemy.engine.base.Engine SELECT order_details.
a_long_key_id AS order_details_a_long_key_id, order_details.order_id AS order_de
tails_order_id, order_details.create_at AS order_details_create_at
FROM order_details
WHERE ? = order_details.order_id
2014-12-09 18:38:49,486 INFO sqlalchemy.engine.base.Engine ('short_term_order_2'
,)
2014-12-09 18:38:49,488 INFO sqlalchemy.engine.base.Engine DELETE FROM order_det
ails WHERE order_details.a_long_key_id = ?
2014-12-09 18:38:49,488 INFO sqlalchemy.engine.base.Engine ('11e4342387457d747ee
b51180c627777',)
2014-12-09 18:38:49,489 INFO sqlalchemy.engine.base.Engine DELETE FROM orders WH
ERE orders.id = ?
2014-12-09 18:38:49,490 INFO sqlalchemy.engine.base.Engine ('short_term_order_2'
,)
2014-12-09 18:38:49,490 INFO sqlalchemy.engine.base.Engine COMMIT




But in the broken case, the last lines will be an error with this message:

sqlalchemy.exc.StatementError: must be str, not bytes (original cause: TypeError
: must be str, not bytes) 'DELETE FROM order_details WHERE order_details.a_long_
key_id = ?' [{'a_long_key_id': b'11e4342387457d747eeb51180c627777'}]




See different versions of type implementations in: class Order_details.
in this code: search for ***change_these_values***



To run:
-in this code: search for ***change_these_values***
-run: python <this file>
 Use python 3.  eg: python 3.4
-can be re-run over and over again since it clears out it's own tables.

"""
import datetime


# sqlalchemy imports
import sqlalchemy as sqla
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy import ForeignKey
from sqlalchemy.orm import relationship, backref




# http://docs.sqlalchemy.org/en/rel_0_9/core/types.html#backend-agnostic-guid-type

from sqlalchemy.types import TypeDecorator, CHAR
import uuid

class GUID(TypeDecorator):
    """Platform-independent GUID type.

    Uses Postgresql's UUID type, otherwise uses
    CHAR(32), storing as stringified hex values.

    """
    impl = CHAR

    def load_dialect_impl(self, dialect):
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(UUID())
        else:
            return dialect.type_descriptor(CHAR(32))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        elif dialect.name == 'postgresql':
            return str(value)
        else:
            if not isinstance(value, uuid.UUID):
                return "%.32x" % uuid.UUID(value)
            else:
                # hexstring
                return "%.32x" % value

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        else:
            return uuid.UUID(value)




class my_long_key__32_char(TypeDecorator):
    """ my_long_key type based on UUID/GUID. Uses db char and python uuid.

    Based on tip from sqlalchemy UUID/GUID docs: Can be modified to store binary in CHAR(16) if desired:
    http://docs.sqlalchemy.org/en/rel_0_9/core/types.html#backend-agnostic-guid-type

    """
    impl = CHAR

    def load_dialect_impl(self, dialect):
        return dialect.type_descriptor(CHAR(32))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        else:
            if not isinstance(value, uuid.UUID):
                return "%.32x" % uuid.UUID(value)
            else:
                # hexstring
                return "%.32x" % value

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        else:
            return uuid.UUID(value)





class my_long_key__all_bytes(TypeDecorator):
    """ my_long_key type based on UUID/GUID. Uses db char and python byte constants

    Based on tip from sqlalchemy UUID/GUID docs: Can be modified to store binary in CHAR(16) if desired:
    http://docs.sqlalchemy.org/en/rel_0_9/core/types.html#backend-agnostic-guid-type

    """
    impl = sqla.types.LargeBinary

    # http://docs.sqlalchemy.org/en/rel_0_9/core/types.html#sqlalchemy.types.TypeDecorator.load_dialect_impl
    def load_dialect_impl(self, dialect):
        return dialect.type_descriptor(sqla.types.LargeBinary)

    # http://docs.sqlalchemy.org/en/rel_0_9/core/types.html#sqlalchemy.types.TypeDecorator.process_bind_param
    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        else:
            #return "E'\\x%s'" % value
            #return bytes.fromhex(value)
            return value

    # http://docs.sqlalchemy.org/en/rel_0_9/core/types.html#sqlalchemy.types.TypeDecorator.process_result_value
    def process_result_value(self, value, dialect):
        if value is None:
            return value
        else:
            #return uuid.UUID(value)
            #return binascii.hexlify(value)
            return value



import binascii
class my_long_key__byte_hex__BROKEN(TypeDecorator):
    """ my_long_key type based on UUID/GUID. Uses db char and python string with hex value (not python byte constant)

    On the python side, python code representation of my_long_key: hex string (not a python byte constant as you would expect).
    The hex string gets converted to byte constant just before writing and reading from postgres.
    eg: 11e4342387457d747712348f7612a5fd

    Based on tip from sqlalchemy UUID/GUID docs: Can be modified to store binary in CHAR(16) if desired:
    http://docs.sqlalchemy.org/en/rel_0_9/core/types.html#backend-agnostic-guid-type

    """
    impl = sqla.types.LargeBinary

    # http://docs.sqlalchemy.org/en/rel_0_9/core/types.html#sqlalchemy.types.TypeDecorator.load_dialect_impl
    def load_dialect_impl(self, dialect):
        return dialect.type_descriptor(sqla.types.LargeBinary)

    # http://docs.sqlalchemy.org/en/rel_0_9/core/types.html#sqlalchemy.types.TypeDecorator.process_bind_param
    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        else:
            #return "E'\\x%s'" % value
            return bytes.fromhex(value)

    # http://docs.sqlalchemy.org/en/rel_0_9/core/types.html#sqlalchemy.types.TypeDecorator.process_result_value
    def process_result_value(self, value, dialect):
        if value is None:
            return value
        else:
            #return uuid.UUID(value)
            return binascii.hexlify(value)



# ##############################################################################################



Base = declarative_base()

class Orders(Base):
    __tablename__ = 'orders'

    id = Column(String, primary_key=True)
    order_name = Column(String)
    details = relationship("Order_details", backref="order",
                          cascade="all, delete, delete-orphan")
    create_at = Column(DateTime)

    def __repr__(self):
        return "<order(%r, %r)>" % (
                self.id, self.order_name
            )



class Order_details(Base):
    __tablename__ = 'order_details'

    
    # ***change_these_values***
    # ****** CHANGE THESE IMPLEMENTATIONS AND SEE SOME WORK BY DOING THE CASCADED DELETE AND OTHERS DON'T:  ********
    # choose an implementation type for a_long_key_id:
    
    # for these cases, use:   python_type_of_long_key_is_hex = True
    #a_long_key_id = Column(GUID, primary_key=True)   # yes, this works!  delete happens
    #a_long_key_id = Column(my_long_key__32_char, primary_key=True)   # yes, this works!  delete happens
    a_long_key_id = Column(my_long_key__byte_hex__BROKEN, primary_key=True)  # DOES NOT WORK
    
    # for this case, use:   python_type_of_long_key_is_hex = False   
    #a_long_key_id = Column(my_long_key__all_bytes, primary_key=True)  # yes, this works!  delete happens


    
    order_id = Column(String, ForeignKey('orders.id'), index=True)
    create_at = Column(DateTime)

    def __repr__(self):
        return "<order_details(%r, %r)>" % (
                self.order_id, self.a_long_key_id
            )




# ***change_these_values***
# python type of long key is either hex string or python 3 byte constant.
# need to configure this according to class Order_details choice
python_type_of_long_key_is_hex = True
#python_type_of_long_key_is_hex = False   # python value is byte string in this case



# ##############################################################################################



def main():
    """
    Generic main
    """
    db_init()




def sqla_engine_get():
    """
    get sqla engine
    """
    # To use a SQLite :memory: database, specify an empty URL:
    o_engine = sqla.create_engine('sqlite://', echo=True)
    return o_engine


def db_init():
    """
    """
    o_engine = sqla_engine_get()
    o_session = Session(bind=o_engine)

    # delete existing tables...
    if True:
        o_session.execute(
            """
            drop table if exists orders ;
            """)
        o_session.execute(
            """
            drop table if exists order_details ;
            """)
        o_session.commit()

    # create orm tables
    Base.metadata.create_all(o_engine)
    o_session.commit()



    # python type settings for constants
    h_long_key_1 = '11e4342387457d747eeb51180c626666'
    h_long_key_2 = '11e4342387457d747eeb51180c627777'
    if python_type_of_long_key_is_hex:
        long_key_1 = h_long_key_1
        long_key_2 = h_long_key_2
    else:
        long_key_1 = bytes.fromhex(h_long_key_1)
        long_key_2 = bytes.fromhex(h_long_key_2)
    print("VALUES FOR LONG KEYS: %(long_key_1)r, %(long_key_2)r" % vars())


    # insert initial data
    # order that stay around
    s_order_id = 'order_1_that_remains'
    o_order = Orders(id=s_order_id, order_name='first order', create_at=datetime.datetime.utcnow() )
    o_session.add(o_order)

    o_detail = Order_details(
        a_long_key_id=long_key_1,
        order_id=s_order_id,
        create_at=datetime.datetime.utcnow() )
    o_session.add(o_detail)
    o_session.commit()

    # order that will be deleted
    s_short_term_order_id = 'short_term_order_2'
    o_order = Orders(id=s_short_term_order_id, order_name='first order', create_at=datetime.datetime.utcnow() )
    o_session.add(o_order)

    o_detail = Order_details(
        a_long_key_id=long_key_2,
        order_id=s_short_term_order_id,
        create_at=datetime.datetime.utcnow() )
    o_session.add(o_detail)
    o_session.commit()

    # delete cascade so should delete order_details also
    o_delete_order = o_session.query(Orders).filter_by(id=s_short_term_order_id).scalar()
    o_session.delete(o_delete_order)
    # this commit causes error
    o_session.commit()



if __name__ == "__main__":
    # execute only if run as a script
    main()


























