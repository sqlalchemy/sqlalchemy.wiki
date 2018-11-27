from sqlalchemy import Column, MetaData
from sqlalchemy.orm import class_mapper
from sqlalchemy.types import Integer
from sqlalchemy.ext import declarative
from sqlalchemy.ext.declarative import declarative_base

metadata = MetaData()
TableBase = declarative_base(metadata=metadata)



class Mixin(object):
    mixin_col = Column(Integer, info={'important': True})

class Table(TableBase, Mixin):
    __tablename__ = 't'
    table_col = Column(Integer, primary_key=True, info={'important': True})

print class_mapper(Table).c.table_col.info  # "{'important': True}"
print class_mapper(Table).c.mixin_col.info  # "{}"
