from sqlalchemy import *
from sqlalchemy.orm import *

ORADB_URL = 'oracle://admhexa:admhexa@hexaq'

db = create_engine(ORADB_URL)
meta = MetaData(db)

class MetaType(object):
    pass

types_table = Table(
    'all_types', MetaData(db),
    Column('owner', String(30), primary_key=True),
    Column('type_name', String(30), primary_key=True),
    autoload=True,
    )

mapper(MetaType, types_table, order_by=None)

create_session().query(MetaType).all()
