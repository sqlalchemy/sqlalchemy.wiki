"""this is a modified version of the basic association example, which illustrates
the usage of the associationproxy extension."""

from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.ext.associationproxy import AssociationProxy
from datetime import datetime

import logging
logging.basicConfig(format='%(message)s')
#logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)

engine = create_engine('sqlite://', echo=True)
metadata = MetaData(engine)

orders = Table('orders', metadata,
    Column('order_id', Integer, primary_key=True),
    Column('customer_name', String(30), nullable=False),
    Column('order_date', DateTime, nullable=False, default=datetime.now()),
    )

items = Table('items', metadata,
    Column('item_id', Integer, primary_key=True),
    Column('description', String(30), nullable=False),
    )

prices = Table('price', metadata,
    Column('price_id', Integer, primary_key=True),
    Column('currency', String(30), nullable=True),
    Column('value', Float, nullable=False)
    )

orderitems = Table('orderitems', metadata,
    Column('order_id', Integer, ForeignKey('orders.order_id'), primary_key=True),
    Column('item_id', Integer, ForeignKey('items.item_id'), primary_key=True),
    Column('price_id',Integer, ForeignKey('price.price_id'), nullable=True)
    )
metadata.create_all()

class Order(object):
    def __init__(self, customer_name):
        self.customer_name = customer_name
    items = AssociationProxy('itemassociations', 'item', creator=lambda x, **kw:OrderItem(x, **kw))

class Item(object):
    def __init__(self, description, price):
        self.description = description

class Price(object):
    def __init__(self, value, currency=None):
        self.value = value
        self.currency = currency

class OrderItem(object):
    def __init__(self, item, price=None):
        self.item = item
        self.price = price

mapper(Order, orders, properties={
    'itemassociations':relation(OrderItem, cascade="all, delete-orphan",
        lazy=True)
})
mapper(Item, items)
mapper(Price, prices)
mapper(OrderItem, orderitems, properties={
    'item':relation(Item, lazy=True,
),
    'price':relation(Price, lazy=True,
                        cascade="all, delete")
})

def price(value):
    return session.query(Price).filter_by(value=value).one()

session = create_session()

# create our catalog
session.save(Price(10.99))
session.save(Price(6.50))
session.save(Price(8.99))
session.save(Price(16.99))
session.save(Price(2.99))
session.flush()
session.save(Item('SA T-Shirt',price(10.99)))
session.save(Item('SA Mug', price(6.50)))
session.save(Item('SA Hat', price(8.99)))
session.save(Item('MySQL Crowbar', price(16.99)))
session.flush()

# function to return items
def item(name):
    return session.query(Item).filter_by(description=name).one()

# function to return price
def price(value):
    return session.query(Price).filter_by(value=value).one()
# create an order
order = Order('john smith')

# append an OrderItem association via the "itemassociations" collection
order.itemassociations.append(OrderItem(item('MySQL Crowbar'), price(10.99)))

# append two more Items via the transparent "items" proxy, which
# will create OrderItems automatically
order.items.append(item('SA Mug'))
order.items.append(item('SA Hat'))

session.save(order)
session.flush()
session.clear()

# query the order, print items
order = session.query(Order).filter_by(customer_name='john smith').one()
for i in order.items:
    print i
order.items = []
order.itemassociations.append(OrderItem(item('MySQL Crowbar'), price(10.99)))
order.items = []
order.itemassociations.append(OrderItem(item('MySQL Crowbar'), price(10.99)))
session.delete(order)
session.flush()

# print items based on the OrderItem collection directly
print [(item.item.description, item.price) for item in order.itemassociations]

# print items based on the "proxied" items collection
print [(item.description) for item in order.items]
