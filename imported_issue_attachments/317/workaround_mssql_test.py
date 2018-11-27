from sqlalchemy import *

db = create_engine('mssql://xx:xxxx@xxxx/dts_test')
conn = db.connect()

md = BoundMetaData(db)

ti = md.table_iterator()
for t in ti:
    print t

property_table = Table(
    'property', md,
    Column('PropertyID', Integer, primary_key=True),
    autoload=True)

deal_table = Table(
    'deal', md,
    Column('DealID', Integer, primary_key=True),
    Column('PropertyID', Integer, ForeignKey("property.PropertyID")),
    autoload=True)

class Property(object):
    def __repr__(self):
        return str(self.PropertyID)

class Deal(object):
    def __repr__(self):
        return str(self.DealID)

prop_mapper = mapper(Property, property_table)
deal_mapper = mapper(Deal, deal_table)

prop_mapper.add_property('deals', relation(Deal, backref="property"))

session = create_session()

query = session.query(Property)
for row in query.select():
    for deal in row.deals:
        print deal