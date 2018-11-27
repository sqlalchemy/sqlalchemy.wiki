import sys,traceback
from sqlalchemy import *

engine = create_engine("sqlite://")
session = create_session(bind_to=engine)

meta = DynamicMetaData()

notes_table = Table('notes', meta,
                Column('id', Integer, primary_key = True),
                        Column('lastchanged', DateTime, nullable=False),
                                Column('content', Unicode(), default='', nullable=False)
                                    )   


tags_table = Table('tags', meta,
                Column('id', Integer, primary_key = True),
                        Column('tag', String(32), nullable=False),
                            )   

notes_tags_table = Table('notes_tags', meta,
                Column('note_id', Integer, ForeignKey("notes.id")),
                        Column('tag_id', Integer, ForeignKey("tags.id"))
                            )   

class Tag(object):
    def __init__(self, tag):
        self.tag = tag 

tag_mapper = mapper(Tag, tags_table)


class Note(object):
    def __init__(self, content, tags=[]):
        self.content     = content
        if tags != []: 
            self.tags = tags

    def __setattr__(self, name, value):
        super(Note, self).__setattr__(name, value)
        if name in ['content', 'tags']:
            self.lastchanged = datetime.datetime.now()

    @classmethod
    def search_by_tags(cls, tags):
        if isinstance(tags, basestring):
            tags = [t for t in tags.split(" ") if t != ""]
        q = session.query(cls)
        return q.select(
                tags_table.c.tag.in_(tags),
                from_obj=[notes_table.join(notes_tags_table).join(tags_table)])

note_mapper = mapper(Note, notes_table,
        properties = {
            'tags' : relation(Tag, secondary=notes_tags_table, backref='notes')
            })


if __name__ == "__main__":
    try:
        print "demonstrating bug with ORM"
        Note.search_by_tags("bla")
        print "bug did not happen!"
    except:
        print "bug exists:"
        traceback.print_exc(file=sys.stdout)


