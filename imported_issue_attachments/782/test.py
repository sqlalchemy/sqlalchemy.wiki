from sqlalchemy import *
from sqlalchemy.orm import *
metadata = MetaData(bind=create_engine('postgres://localhost/test'))
session = create_session()

class TextID(object):
    def __repr__(self):
        return "TextID(%r: %s)" % (self.id, type(self.id).__name__)

text_ids_table = Table('text_ids', metadata,
    Column('id', String, Sequence('text_id_seq'), primary_key=True),
    )

mapper(TextID, text_ids_table)
metadata.create_all()

try:
    saved = TextID()
    session.save(saved)
    session.flush()
    retrieved = session.query(TextID).filter_by(id=saved.id).one()
    saved
    retrieved
    assert saved is retrieved
finally:
    text_ids_table.drop()

