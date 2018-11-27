from __future__ import print_function
#from __future__ import unicode_literals
__metaclass__ = type

from sqlalchemy import Table, Column, MetaData, ForeignKey
from sqlalchemy import Unicode, Integer, DateTime, Boolean
from sqlalchemy.orm import mapper, relation

metadata = MetaData()


pub_author = Table('pub_authors', metadata,
    Column('pub_id', Integer, ForeignKey('pubs.id')),
    Column('author_id', Integer, ForeignKey('authors.id')),
    )


class Author: pass


authors = Table('authors', metadata,
    Column('author_id', Integer, primary_key=True, key='id'),
    Column('author_canonical', Unicode, key='name'),
    )


class Pub: pass


pubs = Table('pubs', metadata,
    Column('pub_id', Integer, primary_key=True, key='id'),
    Column('pub_title', Unicode, key='title'),
    )

mapper(Author, authors, properties={
    'pubs': relation(Pub, secondary=pub_author, backref=u'authors')
    })

mapper(Pub, pubs)


if __name__=='__main__':
    
    from sqlalchemy import create_engine
    engine = create_engine('sqlite://')
    from sqlalchemy.orm import sessionmaker
    session = sessionmaker(bind=engine)()

    a = Author()
