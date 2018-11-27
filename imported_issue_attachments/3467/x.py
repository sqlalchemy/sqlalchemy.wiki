import sqlalchemy as sa
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.dialects.postgresql import ARRAY


topping = sa.Enum('spinach', 'feta', 'pinenuts', name='topping')

Base = declarative_base()

class Pizza(Base):
    __tablename__ = 'pizza'
    id = sa.Column(sa.Integer(), primary_key=True)
    toppings = sa.Column(ARRAY(topping))

engine = sa.create_engine('postgresql:///pytest', echo=True)
topping.create(engine, checkfirst=True)
Base.metadata.create_all(engine)

Session = sessionmaker(engine)
session = Session()

pizza = Pizza(toppings=['feta', 'spinach'])
session.add(pizza)
session.flush()
