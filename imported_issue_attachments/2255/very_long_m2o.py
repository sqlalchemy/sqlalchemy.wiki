'''
Strange (to me) sqlalchemy (tested in v.0.7.2) behavior.
--------------------------------------------------------

uncommenting line #62 will result in:

sqlalchemy.exc.ArgumentError: Remote column 'stratigraphies.id' is not
part of mapping Mapper|SurfaceRes|surface_res. Specify remote_side
argument to indicate which column lazy join condition should bind.

uncommenting lines #65~#79 will result in:

sqlalchemy.exc.ArgumentError: Could not locate any foreign-key-equated,
locally mapped column pairs for primaryjoin condition
'user_stratigraphies.id_prov = provinces.id AND provinces.id_cz =
transm_limits.id_cz AND user_stratigraphies.id_str = stratigraphies.id
AND stratigraphies.id_tec = tech_elements_classes.id AND
tech_elements_classes.id_tu = transm_limits.id_tu'
on relationship ustratatigraphy.transm_limit.
For more relaxed rules on join conditions, the relationship may be
marked as viewonly=True.

'''

from sqlalchemy import create_engine
from sqlalchemy import MetaData, and_
from sqlalchemy import Table, Column, ForeignKey
from sqlalchemy import Integer, Unicode, Boolean, Float

from sqlalchemy.orm import mapper, relationship
from sqlalchemy.orm import sessionmaker

metadata = MetaData()

def initialize_sql(engine):
    metadata.bind = engine
    metadata.create_all()

    mapper(ClimZone, clim_zones)
    mapper(FlowDirection, flow_directions)
    mapper(Province, provinces, properties={
        'clim_zone': relationship(ClimZone, backref='provinces',
                single_parent=True)
        })
    mapper(Stratigraphy, stratigraphies)
    mapper(TechElementClass, tech_elements_classes, properties={
        'stratigraphies': relationship(Stratigraphy,
                backref='tech_element_class', single_parent=True)
    })
    mapper(TechUnit, tech_units, properties={
        'elements': relationship(TechElementClass, backref='unit',
                single_parent=True)
         })
    mapper(TransmLimit, transm_limits, properties={
        'clim_zone': relationship(ClimZone, single_parent=True),
        'tech_unit': relationship(TechUnit, single_parent=True),
    })
    mapper(SurfaceRes, surface_res, properties={
        'flow_direction': relationship(FlowDirection, single_parent=True),
        'tech_unit': relationship(TechUnit, single_parent=True),
    })
    mapper(UserStratigraphy, user_stratigraphies, properties={
        'flow_direction': relationship(FlowDirection, single_parent=True),
        'province': relationship(Province, single_parent=True),
        'stratigraphy': relationship(Stratigraphy, single_parent=True),
        'surface_res': relationship(SurfaceRes, single_parent=True,
                uselist=False,
                primaryjoin=and_(
                    user_stratigraphies.c.id_fd==surface_res.c.id_fd,
                    user_stratigraphies.c.id_str==stratigraphies.c.id,
                    stratigraphies.c.id_tec==tech_elements_classes.c.id,
                    tech_elements_classes.c.id_tu==surface_res.c.id_tu,
                    ),
                foreign_keys=(
                    user_stratigraphies.c.id_fd,
                    user_stratigraphies.c.id_str,
                ),
                remote_side=(surface_res.c.id_tu,),
                viewonly=True
            ),
        'transm_limit': relationship(TransmLimit, single_parent=True,
                uselist=False,
                primaryjoin=and_(
                    user_stratigraphies.c.id_prov==provinces.c.id,
                    provinces.c.id_cz==transm_limits.c.id_cz,
                    user_stratigraphies.c.id_str==stratigraphies.c.id,
                    stratigraphies.c.id_tec==tech_elements_classes.c.id,
                    tech_elements_classes.c.id_tu==transm_limits.c.id_tu,
                    ),
                foreign_keys=(
                    user_stratigraphies.c.id_prov,
                    user_stratigraphies.c.id_str
                ),
                viewonly=True,
                remote_side=(transm_limits.c.id_tu, transm_limits.c.id_cz)
            ),
    })

class GeneralTable(object):
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)

    def __unicode__(self):
        return self.__class__.__name__

    __str__ = __unicode__

class ClimZone(GeneralTable):
    pass

class FlowDirection(GeneralTable):
    pass

class Province(GeneralTable):
    pass

class Stratigraphy(GeneralTable):
    pass

class SurfaceRes(GeneralTable):
    pass

class TechElementClass(GeneralTable):
    pass

class TechUnit(GeneralTable):
    pass

class TransmLimit(GeneralTable):
    pass

class UserStratigraphy(GeneralTable):
    pass

clim_zones = Table('clim_zones', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', Unicode(1), nullable=False),
    )

flow_directions = Table('flow_directions', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', Unicode(256), nullable=False),
    )

provinces = Table('provinces', metadata,
    Column('id', Integer, primary_key=True),
    Column('id_cz', Integer,
            ForeignKey('clim_zones.id', ondelete='CASCADE'),
            nullable=False),
    Column('name', Unicode(256), nullable=False),
    )

stratigraphies = Table('stratigraphies', metadata,
    Column('id', Integer, primary_key=True),
    Column('id_tec', Integer,
            ForeignKey('tech_elements_classes.id', ondelete='CASCADE'),
            nullable=False),
    Column('name', Unicode(64), nullable=False),
    )

surface_res = Table('surface_res', metadata,
    Column('id_fd', Integer,
            ForeignKey('flow_directions.id', ondelete='CASCADE'),
            primary_key=True),
    Column('id_tu', Integer,
            ForeignKey('tech_units.id', ondelete='CASCADE'),
            primary_key=True),
    Column('rse', Float, nullable=False),
    Column('rsi', Float, nullable=False),
    )

tech_elements_classes = Table('tech_elements_classes', metadata,
    Column('id', Integer, primary_key=True),
    Column('id_tu', Integer,
            ForeignKey('tech_units.id', ondelete='CASCADE'),
            nullable=False),
    Column('name', Unicode(256), nullable=False),
    )

tech_units = Table('tech_units', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', Unicode(256), nullable=False),
    )

transm_limits = Table('transm_limits', metadata,
    Column('id_cz', Integer,
            ForeignKey('clim_zones.id', ondelete='CASCADE'),
            primary_key=True),
    Column('id_tu', Integer,
            ForeignKey('tech_units.id', ondelete='CASCADE'),
            primary_key=True),
    Column('limit', Float, nullable=False),
    )

user_stratigraphies = Table('user_stratigraphies', metadata,
    Column('id', Integer, primary_key=True),
    Column('id_str', Integer,
            ForeignKey('stratigraphies.id', ondelete='CASCADE'),
            nullable=False),
    Column('id_fd', Integer,
            ForeignKey('flow_directions.id', ondelete='CASCADE'),
            nullable=False),
    Column('id_prov', Integer,
            ForeignKey('provinces.id', ondelete='CASCADE'),
            nullable=False),
    Column('name', Unicode(256), nullable=False),
    )

if __name__ == "__main__":
    engine = create_engine('sqlite:///:memory:', echo=False)
    DBSession = sessionmaker(bind=engine)
    initialize_sql(engine)

    session = DBSession()

    cz = ClimZone(name=u"A")

    fd = FlowDirection(name=u'ascendent')

    prov = Province(name=u'MI')
    prov.clim_zone = cz

    tu = TechUnit(name=u"walls")

    sr = SurfaceRes(rsi=0, rse=1)
    sr.flow_direction = fd
    sr.tech_unit = tu
    session.add(sr)

    tec = TechElementClass(name=u"internal")
    tec.unit = tu

    strat = Stratigraphy(name=u'strat')
    strat.tech_element_class = tec

    tl = TransmLimit(limit=1)
    tl.clim_zone = cz
    tl.tech_unit = tu
    session.add(tl)

    ustrat = UserStratigraphy(name=u'my strat')
    ustrat.stratigraphy = strat
    ustrat.province = prov
    ustrat.flow_direction = fd

    session.add(ustrat)
    session.flush()

    assert sr is ustrat.surface_res
    print u"sr is ustrat.surface_res"

    assert tl is session.query(TransmLimit).filter(and_(
                    user_stratigraphies.c.id_prov==provinces.c.id,
                    provinces.c.id_cz==transm_limits.c.id_cz,
                    user_stratigraphies.c.id_str==stratigraphies.c.id,
                    stratigraphies.c.id_tec==tech_elements_classes.c.id,
                    tech_elements_classes.c.id_tu==transm_limits.c.id_tu,
                    )).one()
    print u"""tl is session.query(TransmLimit).filter(and_(
                    user_stratigraphies.c.id_prov==provinces.c.id,
                    provinces.c.id_cz==transm_limits.c.id_cz,
                    user_stratigraphies.c.id_str==stratigraphies.c.id,
                    stratigraphies.c.id_tec==tech_elements_classes.c.id,
                    tech_elements_classes.c.id_tu==transm_limits.c.id_tu,
                    )).one()"""

    session.commit()