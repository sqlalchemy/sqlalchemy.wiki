import sqlalchemy
from sqlalchemy import orm
from sqlalchemy import schema
from sqlalchemy import types
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.ext.associationproxy import association_proxy
from sqlalchemy.ext.orderinglist import ordering_list


metadata = schema.MetaData()
BaseObject = declarative_base(metadata=metadata)


class FolderImage(BaseObject):
    __tablename__ = 'folder_image'

    image_id = schema.Column(types.Integer(),
        schema.ForeignKey('image.id'), primary_key=True)
    folder_id = schema.Column(types.Integer(),
        schema.ForeignKey('folder.id'), primary_key=True)
    position = schema.Column(types.Integer())

    def __init__(self, image=None, **kw):
        BaseObject.__init__(self, image_id=image.id, **kw)


class Image(BaseObject):
    __tablename__ = 'image'
    id = schema.Column(types.Integer(), primary_key=True, autoincrement=True)


class Folder(BaseObject):
    __tablename__ = 'folder'

    id = schema.Column(types.Integer(), primary_key=True, autoincrement=True)
    _images = orm.relationship('FolderImage', order_by=[FolderImage.position],
        collection_class=ordering_list('position'))
    images = association_proxy('_images', 'image')


engine = sqlalchemy.create_engine('sqlite:///:memory:')
metadata.create_all(engine)
sm = orm.sessionmaker(bind=engine)

session = orm.scoped_session(sm)

img = Image()
folder = Folder(images=[img])
session.add(folder)
session.flush()
folder.images = [img]
session.flush()
