#!/usr/bin/env python
# encoding: utf-8

from sqlalchemy import (Table, Column, ForeignKey, MetaData, Integer, Boolean,
                        DateTime, Float)
from sqlalchemy import create_engine, select, and_, or_, func
from sqlalchemy.orm import (mapper, scoped_session, sessionmaker, dynamic_loader,
                            column_property, Query)

from datetime import datetime

engine = create_engine("sqlite://")

session = scoped_session(sessionmaker())
session.configure(bind=engine)

metadata = MetaData()
metadata.bind = engine

class Base(object):
    query = session.query_property(Query)

    def __init__(self, **kw):
        for key, value in kw.items():
            setattr(self, key, value)
        session.add(self)

class Transaction(Base):
    pass

class Order(Base):
    pass

class Vat(Base):
    pass

transactions = Table(
    'transactions', metadata,
    Column('id', Integer, primary_key=True),
    Column('order_id', Integer, ForeignKey('orders.order_id')),
    Column('net_amount', Float),
)

orders = Table(
    'orders', metadata,
    Column('order_id', Integer, primary_key=True),
    Column('order_date', DateTime),
)

vat_rates = Table(
    'vat_rates', metadata,
    Column('vat_id', Integer, primary_key=True),
    Column('vat_percentage', Integer),
    Column('vat_validfrom', DateTime),
    Column('vat_validuntil', DateTime, nullable=True),
)

mapper(Order, orders,
       properties={
           'transactions': dynamic_loader(Transaction),
       }
      )
mapper(Vat, vat_rates)


mapper(Transaction, transactions, properties={
    'gross_total': column_property(select(
         [ transactions.c.net_amount * (1 + vat_rates.c.vat_percentage) ],
         and_(
             transactions.c.order_id == orders.c.order_id,
             orders.c.order_date > vat_rates.c.vat_validfrom,
             or_(
                 orders.c.order_date < vat_rates.c.vat_validuntil,
                 vat_rates.c.vat_validuntil == None
            )
         )
       ).correlate(transactions).as_scalar()
    )
})

metadata.create_all()

v = Vat(vat_percentage=.1,
        vat_validfrom=datetime(2011, 1, 1, 0, 0, 0),
        vat_validuntil=datetime(2011, 6, 1, 0, 0, 0))

v = Vat(vat_percentage=.2,
        vat_validfrom=datetime(2011, 6, 1, 0, 0, 0),
        vat_validuntil=None)

o = Order(order_date=datetime(2011, 3, 1, 0, 0, 0))
o.transactions.append(Transaction(net_amount=10))
o.transactions.append(Transaction(net_amount=20))

o = Order(order_date=datetime(2011, 7, 1, 0, 0, 0))
o.transactions.append(Transaction(net_amount=10))
o.transactions.append(Transaction(net_amount=20))

session.flush()

# column_property works on instances.
for o in Order.query:
    for t in o.transactions:
        print t.gross_total

# This select works on the actual column.
print Transaction.query.value(func.sum(Transaction.net_amount))

# But not on the column_property in class context.
print Transaction.query.value(func.sum(Transaction.gross_total))
