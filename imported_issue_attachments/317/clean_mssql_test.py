from sqlalchemy import *

db = create_engine('mssql://xx:xxxx@xxx/dts_test')
conn = db.connect()

md = BoundMetaData(db)

property = Table('property', md, autoload=True)
deal = Table('deal', md, autoload=True)

class Property(object):
    def __repr__(self):
        return str(self.PropertyID)

class Deal(object):
    def __repr__(self):
        return str(self.DealID)

prop_mapper = mapper(Property, property)
deal_mapper = mapper(Deal, deal)

prop_mapper.add_property('deals', relation(Deal))

session = create_session()
query = session.query(Property)

print query.count()