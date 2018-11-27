from __future__ import absolute_import, print_function

from sqlalchemy import *
from sqlalchemy.ext.orderinglist import ordering_list
from sqlalchemy.orm import *
import sqlalchemy.ext.declarative
import unittest

Base = sqlalchemy.ext.declarative.declarative_base()
engine = create_engine('sqlite:///:memory:')
Session = sessionmaker(bind=engine)

class VersionTracker(MapperExtension):
    def before_update(self, mapper, connection, instance):
        print("\tupdating version, instance = {0}, old version = {1}".format(
            instance, instance.version))
        instance.version = instance.version + 1
        return EXT_CONTINUE

def make_repr(*attrs):
    return lambda self: _repr2(self, attrs)

class ShoppingList(Base):
    __tablename__ = 'shopping_lists'
    __mapper_args__ = {'extension': VersionTracker()}
    __serializables__ = ['shopping_list_id', 'name', 'version']
    __repr__ = make_repr(*(__serializables__ + ['children']))

    shopping_list_id = Column(Integer, primary_key=True)
    name = Column(String, default='')
    version = Column(Integer, default=0)

class ShoppingListItem(Base):
    __tablename__ = 'shopping_list_items'
    __mapper_args__ = {'extension': VersionTracker()}
    __serializables__ = ['shopping_list_id', 'item_id', 'text', 'version']
    __repr__ = make_repr(*(__serializables__ + ['children']))

    shopping_list_id = Column(Integer, ForeignKey(ShoppingList.shopping_list_id), primary_key=True)
    item_id = Column(Integer, primary_key=True)
    text = Column(String, default='')
    version = Column(Integer, default=0)

ShoppingList.children = relation(
    ShoppingListItem,
    lazy=False,
    cascade='all, delete-orphan',
    passive_updates=False,
    primaryjoin=(ShoppingList.shopping_list_id==ShoppingListItem.shopping_list_id))

def _repr2(self, attrs):
    args = []
    for attr in sorted(attrs):
        try:
            args.append('{0}={1!r}'.format(attr, self.__dict__[attr]))
        except UnicodeError:
            args.append('{0}=<unprintable>'.format(attr))
        except KeyError:
            pass
    args = ', '.join(args)
    return '{self.__class__.__name__}({args})'.format(**locals())

def get_shopping_item(session, item_id):
    return (session.query(ShoppingListItem)
                .filter_by(item_id=item_id)
                .first())

def get_shopping_list(session, list_id):
    return (session.query(ShoppingList)
                .filter_by(shopping_list_id=list_id)
                .first())

def make_shopping_item(shopping_list_id, item_attrs):
    return ShoppingListItem(shopping_list_id=shopping_list_id, **item_attrs)

def make_shopping_list(list_attrs):
    child_attrs = list_attrs.pop('children', None)
    shopping_list = ShoppingList(**list_attrs)
    if child_attrs is not None:
        for c in child_attrs:
            child = make_shopping_item(shopping_list.shopping_list_id, c)
            shopping_list.children.append(child)
    return shopping_list

def update_shopping_item(session, updated_item):
    existing_list = get_shopping_list(session, updated_item.shopping_list_id)
    for i, item in enumerate(existing_list.children):
        if item.item_id == updated_item.item_id:
            existing_list.children[i] = updated_item
            break
    return session.merge(updated_item)

class ShoppingModelTest(unittest.TestCase):
    def test_version_update_item(self):
        session = Session()
        shopping_list = make_shopping_list(
                {   'name': "Two Item List",
                    'shopping_list_id': 42,
                    'children': [
                         {'text': "item A", 'item_id': 1},
                         {'text': "item B", 'item_id': 2}]})
        session.add(shopping_list )
        session.flush()  # need to flush before all the default values are assigned
        print(shopping_list)
        orig_list_version = shopping_list.version
        orig_item = shopping_list.children[0]
        orig_item_version = shopping_list.children[0].version
        print(orig_item)
        updated_item = make_shopping_item(
                shopping_list.shopping_list_id, 
                {'item_id': orig_item.item_id, 'text': 'item C'})
        print(updated_item)
        updated_item = update_shopping_item(session, updated_item)

        print("0.5: the flush will trigger the ShoppingListItem VersionTracker")
        session.flush()
        session.expunge_all()
        updated_item = get_shopping_item(session, orig_item.item_id)
        self.assertEqual(orig_item_version + 1, updated_item.version)
        shopping_list = get_shopping_list(session, shopping_list.shopping_list_id)
        self.assertEqual(orig_list_version + 1, shopping_list.version)

Base.metadata.create_all(engine)
unittest.main()
