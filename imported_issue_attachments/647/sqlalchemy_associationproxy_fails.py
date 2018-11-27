from sqlalchemy import *
from sqlalchemy.ext.associationproxy import association_proxy

metadata = MetaData()

articles_table = Table('articles', metadata,
    Column('article_id', Integer, primary_key = True),
    Column('headline', String(150), key='headline'),
    Column('body', TEXT, key='body'),
)

keywords_table = Table('keywords', metadata,
    Column('keyword_id', Integer, primary_key = True),
    Column('keyword_name', String(50))
)

itemkeywords_table = Table('article_keywords', metadata,
    Column('article_id', Integer, ForeignKey("articles.article_id")),
    Column('keyword_id', Integer, ForeignKey("keywords.keyword_id"))
)

engine = create_engine('sqlite:///')
metadata.create_all(engine)

session = create_session(bind_to=engine)

class Keyword(object):
    def __init__(self, name):
        self.keyword_name = name

class Article(object):
    # create "keywords" proxied association.
    # the collection is called 'keyword_associations', the endpoint
    # attribute of each association object is called 'keyword'.  the 
    # class itself of the association object will be figured out automatically  .
    keywords = association_proxy('keyword_associations', 'keyword')

class KeywordAssociation(object):
	# comment out the following line and the script runs
    def __init__( self, **kwargs ): pass
    pass

# create mappers normally
# note that we set up 'keyword_associations' on Article,
# and 'keyword' on KeywordAssociation.
mapper(Article, articles_table, properties={
    'keyword_associations':relation(KeywordAssociation, lazy=False, cascade="all, delete-orphan")
    }
)
mapper(KeywordAssociation, itemkeywords_table,
    primary_key=[itemkeywords_table.c.article_id, itemkeywords_table.c.keyword_id],
    properties={
        'keyword' : relation(Keyword, lazy=False), 
    }
)
mapper(Keyword, keywords_table)

# now, Keywords can be attached to an Article directly;
# KeywordAssociation will be created by the association_proxy, and have the 
# 'keyword' attribute set to the new Keyword.
# note that these KeywordAssociation objects will not have a User attached to them.
article = Article()
article.keywords.append(Keyword('blue'))
article.keywords.append(Keyword('red'))
session.save(article)
session.flush()

# the "keywords" collection also returns the underlying Keyword objects
article = session.query(Article).get_by(article_id=12)
#for k in article.keywords:
#    print "Keyword:", k.keyword_name

# the original 'keyword_associations' relation exists normally with no awareness of the proxy
#article.keyword_associations.append(KeywordAssociation())
#print [ka for ka in article.keyword_associations]