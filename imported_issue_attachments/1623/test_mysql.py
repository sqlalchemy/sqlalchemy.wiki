from sqlalchemy import *

metadata = MetaData('mysql:///test')

test_table = Table('test', metadata,
    Column('id', Integer, primary_key=True),
    Column('field0', String))

metadata.create_all()

