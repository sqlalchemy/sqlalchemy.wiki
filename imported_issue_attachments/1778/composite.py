#! /usr/bin/env python
import sqlalchemy as sa
import sqlalchemy.orm as orm

db_uri = 'postgresql://_login_:_pass_@_host_:_port_/_base_'

metadata = sa.MetaData()


class PubliLink(object):

    def __init__(self, **kwargs):
        for k in kwargs:
            if not hasattr(type(self), k):
                raise TypeError('%r is an invalid keyword argument for %s' %
                                (k, type(self).__name__))
            setattr(self, k, kwargs[k])


def create_all(engine):
    engine.execute('''\
CREATE TABLE publi_link (
-- Publication links
    link_id SERIAL,
    link_rev SMALLINT,
    article_id INTEGER,
    url VARCHAR(2000),
    PRIMARY KEY (link_id, link_rev)
);
''')


def main():
    engine = sa.create_engine(db_uri, convert_unicode=True, echo=True)
    create_all(engine)
    metadata.reflect(bind=engine)
    publi_link = metadata.tables['publi_link']
    orm.mapper(PubliLink, publi_link)
    PubliLink.__table__ = publi_link

    sa_session = orm.sessionmaker(bind=engine)()

    for c in publi_link.columns:
        print repr(c)

    values = dict(article_id=123, url='fake://url', link_rev=0)
    #sa_session.execute(publi_link.insert().values(**values))
    link = PubliLink(**values)
    sa_session.add(link)
    sa_session.commit()


if __name__ == '__main__':
    print "SQLAlchemy", sa.__version__
    main()
