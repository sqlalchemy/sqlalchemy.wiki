from sqlalchemy import *

# This part is taken verbatim from http://www.sqlalchemy.org/docs/07/orm/extensions/mutable.html#

from sqlalchemy.types import TypeDecorator, VARCHAR
import json

class JSONEncodedDict(TypeDecorator):
    "Represents an immutable structure as a json-encoded string."

    impl = VARCHAR

    def process_bind_param(self, value, dialect):
        if value is not None:
            value = json.dumps(value)
        return value

    def process_result_value(self, value, dialect):
        if value is not None:
            value = json.loads(value)
        return value


import collections
from sqlalchemy.ext.mutable import Mutable

class MutationDict(Mutable, collections.MutableMapping, dict):
    @classmethod
    def coerce(cls, key, value):
        "Convert plain dictionaries to MutationDict."

        if not isinstance(value, MutationDict):
            if isinstance(value, dict):
                return MutationDict(value)

            # this call will raise ValueError
            return Mutable.coerce(key, value)
        else:
            return value

    def __setitem__(self, key, value):
        "Detect dictionary set events and emit change events."

        dict.__setitem__(self, key, value)
        self.changed()

    def __delitem__(self, key):
        "Detect dictionary del events and emit change events."

        dict.__delitem__(self, key)
        self.changed()


from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session

engine = create_engine("sqlite://")
metadata = MetaData(bind=engine)
Base = declarative_base(metadata=metadata)

class MyDataClass(Base):
    __tablename__ = 'my_data'
    id = Column(Integer, primary_key=True)
    data = Column(MutationDict.as_mutable(JSONEncodedDict))

metadata.create_all()
s = Session()

f = MyDataClass(data={'value1':'foo'})

s.add(f)
s.commit()

s.refresh(f)
print "Retrieved:", f.data # -> None

try:
    f.data = {'foo': 'bar'}
    print "Looks like [issue #2143] was fixed, yay! moving on."
except NameError, e:
    print "Raised NameError as expected from [issue #2143]... moving on."

f.data.update({'foo': 'bar'})
print "Saving:", f.data # -> {'foo': 'bar'}

s.commit()

s.refresh(f)
print "Retrieved:", f.data # -> {}

f.data['baz'] = 'qux'
print "Saving:", f.data # -> {'baz': 'qux'}

s.commit()

s.refresh(f)
print "Retrieved:", f.data # -> {}


""" My results on -r7586 (tip)

$ python mutable_data_dict_column.py
Retrieved: None
Saving: {'foo': 'bar'}
Retrieved: {}
Saving: {'baz': 'qux'}
Retrieved: {}

"""
