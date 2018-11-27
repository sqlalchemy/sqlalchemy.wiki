import pkg_resources
pkg_resources.require('SQLAlchemy>=0.6.3')

import sqlalchemy
from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.ext.declarative import declarative_base

syb_engine = create_engine('sybase+pysybase://xxxx:xxxx@xxxx/old')
syb_Session = sqlalchemy.orm.sessionmaker(bind=syb_engine)
syb_session = syb_Session()
SybBase = declarative_base()

pg_engine = create_engine('postgresql://xxxx.xxxx@xxxx/new')
pg_Session = sqlalchemy.orm.sessionmaker(bind=pg_engine)
pg_session = pg_Session()
PgBase = declarative_base()


class SybKontakt(SybBase):
    __tablename__ = 'kontakt'

    kontakt_id = Column(Integer, primary_key=True)


class PgKontakt(PgBase):
    __tablename__ = 'kontakt'

    kontakt_id = Column(Integer, primary_key=True)
    old_kontakt_id = Column(Integer)


syb_rows = syb_session.query(SybKontakt).order_by(SybKontakt.kontakt_id)
for row in syb_rows:
    print type(row.kontakt_id)
    pg_k = PgKontakt()
    pg_k.old_kontakt_id = row.kontakt_id
    pg_session.add(pg_k)
    pg_session.commit()
