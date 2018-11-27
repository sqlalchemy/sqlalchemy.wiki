from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Location(Base):
    __tablename__ = 'location'

    id = Column(Integer, primary_key=True)
    type = Column(String(128), nullable=False)
    name = Column(String(128), nullable=False)
    __mapper_args__ = {'polymorphic_on': type,
                       'polymorphic_identity': __tablename__}

class DistrictJoined(Location):
    __tablename__ = 'district'

    id = Column(Integer, ForeignKey(Location.id), primary_key=True)
    __mapper_args__ = {'inherit_condition': id == Location.id,
                       'polymorphic_identity': __tablename__}

class CommuneJoined(Location):
    __tablename__ = 'commune'

    id = Column(Integer, ForeignKey(Location.id), primary_key=True)
    district_id = Column(Integer, ForeignKey(DistrictJoined.id))
    district = relation(DistrictJoined, primaryjoin=district_id
                        == DistrictJoined.id)
    __mapper_args__ = {'inherit_condition': id == Location.id,
                       'polymorphic_identity': __tablename__}

class LocalityJoined(Location):
    __tablename__ = 'locality'

    id = Column(Integer, ForeignKey(Location.id), primary_key=True)
    commune_id = Column(Integer, ForeignKey(CommuneJoined.id))
    commune = relation(CommuneJoined, primaryjoin=commune_id == CommuneJoined.id)

    __mapper_args__ = {'inherit_condition': id == Location.id,
                       'polymorphic_identity': __tablename__}

class DistrictSingle(Base):
    __tablename__ = 'district_s'

    id = Column(Integer, primary_key=True)
    name = Column(String)

class CommuneSingle(Base):
    __tablename__ = 'commune_s'

    id = Column(Integer, primary_key=True)
    name = Column(String)
    district_id = Column(Integer, ForeignKey(DistrictSingle.id))
    district = relation(DistrictSingle)

class LocalitySingle(Base):
    __tablename__ = 'locality_s'

    id = Column(Integer, primary_key=True)
    commune_id = Column(Integer, ForeignKey(CommuneSingle.id))
    commune = relation(CommuneSingle)

engine = create_engine('sqlite:///:memory:', echo = True)

Base.metadata.create_all(engine)

s = Session(engine)

s.query(LocalitySingle).filter(
    LocalitySingle.commune.has(
        CommuneSingle.district.has(DistrictSingle.name=='foo')
    )
).all()

lj = aliased(LocalityJoined, name="lj")
cj = aliased(CommuneJoined, name="cj")

s.query(lj).filter(
    lj.commune.has(
        CommuneJoined.district.has(DistrictJoined.name=='foo')
    )
).all()

s.query(LocalityJoined).filter(
    LocalityJoined.commune.has(
        CommuneJoined.district.has(DistrictJoined.name=='foo')
    )
).all()

