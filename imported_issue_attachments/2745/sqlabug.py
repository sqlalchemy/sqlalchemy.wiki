from sqlalchemy import Column, Integer, Enum
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy import event

Base = declarative_base()

engine = create_engine('postgresql://username:password@localhost:5432/database')


class ContinentSet(Base):
    __tablename__ = 'continent_set'

    id = Column(Integer, primary_key=True)
    continent_codes = Column(ARRAY(Enum(*['AF', 'AN', 'AS', 'EU', 'NA', 'OE', 'SA'], name='continent_code')))


# Uncomment the next three lines to work around this bug
# def _create_continent_type(*a, **kw):
#     ContinentSet.__table__.columns['continent_codes'].type.item_type.create(engine)
# event.listen(ContinentSet.__table__, 'before_create', _create_continent_type)


metadata = Base.metadata
metadata.create_all(engine)
