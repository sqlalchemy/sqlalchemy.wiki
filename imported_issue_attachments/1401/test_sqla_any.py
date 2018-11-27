#!/usr/bin/python -u
from sqlalchemy import Column, Integer, create_engine, String, ForeignKey
from sqlalchemy.orm import sessionmaker, relation
from sqlalchemy.ext.declarative import declarative_base
 
Base = declarative_base()

class Item(Base):
    __tablename__ = 'item'
    id = Column(Integer, primary_key=True)
    group_id = Column(Integer,ForeignKey('item.group_id'))
    # relation on all items with same group_id, including self
    group = relation('Item') 

engine = create_engine('sqlite://')
Base.metadata.create_all(engine)
session = sessionmaker(engine)()
 
def main():
    item1 = Item(id = 1, group_id = 1)
    item2 = Item(id = 2, group_id = 1)
    item3 = Item(id = 3, group_id = 2)
    session.add_all([item1, item2, item3])
    session.flush()

    # Select items where nobody in the group has id of 2.
    # This should exclude items #1 and #2.
    # (They are grouped together and one of them has id of 2).
    # This should include item #3 (which is in its own group).
    # Therefore, expected result is count of 1.
    assert 1 == session.query(Item).filter(~Item.group.any(id = 2)).count()

if __name__ == '__main__':
    main()
