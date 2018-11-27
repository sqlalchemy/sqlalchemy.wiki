from sqlalchemy import create_engine
from sqlalchemy import orm
from sqlalchemy import schema
from sqlalchemy import types
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.ext.associationproxy import association_proxy
from sqlalchemy.orm.collections import attribute_mapped_collection


engine = create_engine('sqlite:///', echo=True)
Session = orm.sessionmaker(bind=engine)
metadata = schema.MetaData()
BaseObject = declarative_base(metadata=metadata)


class ArticleAttribute(BaseObject):
    """Extra data associated with an article."""
    __tablename__ = 'article_metadata'

    article_id = schema.Column(types.Integer(),
            schema.ForeignKey('article.id', onupdate='CASCADE', ondelete='CASCADE'),
            primary_key=True)
    field = schema.Column(types.String(32), primary_key=True)
    value = schema.Column(types.String(182))

    def __init__(self, field=None, value=None, article_id=None):
        self.field = field
        self.value = value
        self.article_id = article_id


class Article(BaseObject):
    __tablename__ = 'article'

    id = schema.Column(types.Integer(),
            schema.Sequence('article_id_seq', optional=True),
            primary_key=True, autoincrement=True)

    _attributes = orm.relationship(ArticleAttribute,
            cascade='save-update,merge,delete-orphan,delete,expunge,refresh-expire',
            collection_class=attribute_mapped_collection(ArticleAttribute.field))
    attributes = association_proxy('_attributes', 'value')


metadata.create_all(engine)

session = Session()
article = Article()
session.add(article)
article.attributes.update({'foo': 'bar'})
session.commit()
session.expunge_all()
art = session.query(Article).first()
assert art.attributes=={'foo': 'bar'}
