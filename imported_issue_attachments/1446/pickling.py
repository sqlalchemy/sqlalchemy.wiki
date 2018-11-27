
import pickle
from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.ext.associationproxy import *

__metaclass__ = type

meta = MetaData()

thing_table = Table("things", meta, 
                    Column("name", String, 
                           primary_key=True))

tag_table = Table("tags", meta, 
                  Column("label", String, 
                         primary_key=True))

thing_tag_table = Table("thing_tags", meta,
                        Column("thing", String, 
                               ForeignKey("things.name"), 
                               primary_key=True),
                        Column("tag", String, 
                               ForeignKey("tags.label"), 
                               primary_key=True))


class Thing:
    tags = association_proxy('_tags', 'label')

class Tag:
    def __init__(self, label):
        self.label = label

orm.mapper(Tag, tag_table)
orm.mapper(Thing, thing_table,
           properties={
               '_tags': orm.relation(Tag,
                                     secondary=thing_tag_table)
            })

t = Thing()
t.tags.append("good")
pickle.dumps(t)

