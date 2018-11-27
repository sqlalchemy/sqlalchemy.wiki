class Item(object):
    def __repr__(self):
        return "<Item %s>" % self.id

from sqlalchemy import create_engine
engine = create_engine("sqlite:///bleh.db")

from sqlalchemy import Table, Column, \
	Integer, Float, Text, UnicodeText, Unicode, ForeignKey, \
	MetaData

metadata = MetaData()

items = Table('items', metadata,
	Column('id', Integer, primary_key=True)
	)

from sqlalchemy.orm import mapper
mapper(Item, items)

metadata.create_all(engine) 

from sqlalchemy.orm import sessionmaker
sessionmaker = sessionmaker(bind=engine, 
		autoflush=True, 
                autocommit=True)

session = sessionmaker()
session.begin()
item = Item()
session.save(item)
session.commit()
