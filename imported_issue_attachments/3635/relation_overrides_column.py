from sqlalchemy.engine import create_engine
from sqlalchemy.types import Integer, String
from sqlalchemy.schema import Column, ForeignKey, Table, MetaData
from sqlalchemy.orm import sessionmaker, relation, mapper, synonym
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Customer(Base):
    __tablename__ = "customer"
    name = Column(String(32), primary_key=True)


class Order(Base):
    __tablename__ = "order"

    order_no = Column(Integer, primary_key=True)
    customer_name = Column(String(32), ForeignKey(Customer.name), nullable=False)
    customer = relation(Customer)

    def __init__(self):
        self.customer = None  # this causes the problem


engine = create_engine("sqlite:///", echo=True)
Base.metadata.create_all(engine)

session = sessionmaker(engine, autoflush=False)()

c = Customer(name="William")
session.add(c)
session.commit()

o = Order()
o.customer_name = "William"
session.add(o)
session.commit()
