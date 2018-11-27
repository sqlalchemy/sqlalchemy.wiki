# -*- coding: utf-8 -*-

from pprint import pprint
from sqlalchemy import sql, orm, engine, schema, types

db_engine = engine.create_engine('postgresql+psycopg2://xxx:xxx@dev/bbpf2',
                                 echo=False)

db_meta = schema.MetaData(bind=db_engine, reflect=True)

Session = orm.scoped_session(orm.sessionmaker(autoflush=True, 
                                              autocommit=False))
Session.configure(bind=db_engine)
session = Session()


def init_models(*args, **kwargs):

    table = db_meta.tables

    table_content = schema.Table('content', db_meta,
        schema.Column('container_id', types.Integer(),
                  schema.ForeignKey('folder.content_id', use_alter=False,
                                    name='fk_folder')),

        schema.Column('icon_content_id', types.Integer(),
                  schema.ForeignKey('data.content_id', use_alter=False,
                                    name='fk_data')),
        autoload=True, 
        extend_existing=True, 
        autoload_replace=True,
        autoload_with = db_engine)

    def _get_type_id(name):
        """ This function returns the content_type ID for a given name """

        t = table["content_type"]

        q = sql.select([t.c.id]).where(t.c.name == name)

        content_type_id = session.execute(q).scalar()

        if not content_type_id:
            raise ValueError('Missing content type : %s' % name)

        return content_type_id

    ###########
    # Mappers #
    ###########

    orm.mapper(ContentType, table['content_type'])

    orm.mapper(State, table['state'])

    orm.mapper(Tag, table['tag'])

    orm.mapper(Human, table['human'])

    orm.mapper(MimeMajor, table['mime_major'])

    orm.mapper(Mime, table['mime'],
        properties = {
            'major' : orm.relationship(MimeMajor, lazy = 'joined')
        })

    orm.mapper(Content, table['content'],
        polymorphic_on = table['content'].c.content_type_id,
        properties = {
            'owner' : orm.relationship(
                Human,
                lazy = 'joined',
                innerjoin = True,
#                backref = orm.backref('contents', lazy = 'dynamic',
#                                      cascade='all, delete-orphan')
            ),

            'state' : orm.relationship(
                State,
                lazy = 'joined',
                innerjoin = True,
                uselist = False
            ),

            'type' : orm.relationship(
                ContentType, 
                lazy = 'joined',
                innerjoin = True,
                uselist = False
            ),

            'polymorphic_children' : orm.relationship(
                ContentType,
                secondary = table['content_polymorphic_loading_content_type']
            ),

            'tags' : orm.relationship(
                Tag,
                secondary = table['content_tag']
            ),

            'parent' : orm.relationship(
                Folder,
                primaryjoin = table['folder'].c.content_id == \
                              table['content'].c.container_id,
                innerjoin = True,
                uselist = False
            ),

            'icon' : orm.relationship(
                File,
                lazy = 'joined',
                primaryjoin = table['data'].c.content_id == \
                              table['content'].c.icon_content_id,
                uselist = False
            )
        })

    orm.mapper(File, table['data'], inherits = Content,
        polymorphic_identity = _get_type_id('file'),
        inherit_condition = table['data'].c.content_id ==\
                            table['content'].c.id,
        properties = {
            'mime' : orm.relationship(
                Mime,
                lazy = 'joined'
            )
        })

    orm.mapper(Folder, table['folder'], inherits = Content,
        polymorphic_identity = _get_type_id('folder'),
        inherit_condition = table['folder'].c.content_id ==\
                            table['content'].c.id)

    orm.mapper(Page, table['page'], inherits = Content,
        polymorphic_identity = _get_type_id('page'))


class Content(object):
    query = Session.query_property()

    def __init__(self, **kwargs):
        pprint(kwargs)
        for key in kwargs:
            setattr(self, key, kwargs[key])

class Folder(Content):
    pass

class ContentType(object):
    pass

class State(object):
    pass

class Tag(object):
    pass

class Human(object):
    query = Session.query_property()

class Mime(object):
    pass

class MimeMajor(object):
    pass

class Page(Content):
    pass

class File(Content):
    pass

init_models()

# Fake data
data = {
    'body': u'<p>oui</p>',
    'description': u'oui',
    'effective': None,
    'title': u'oui',
    'container': Folder.query.get(1),
    'expiration': None,
    'exclude_nav': False, 
    'icon': None, 
    'tags': [], 
    'owner': Human.query.get(1),
    'weight' : 10,
    'state_id' : 1
}
page = Page(**data)

session.add(page)
session.commit()
