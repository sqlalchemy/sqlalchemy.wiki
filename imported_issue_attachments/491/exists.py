from sqlalchemy import *


db = create_engine('sqlite:///', echo=True)
metadata = BoundMetaData(db)

test = Table(
    'test', metadata,
    Column('id', Integer, primary_key=True),
    Column('x', String),
    Column('y', String)
    )

metadata.create_all()
try:
    conn = db.contextual_connect()
    
#     i = test.insert()
#     conn.execute(i, x='x', y='z')

    # Test if select works without a from clause
    query = select([text('1 + 1')])
    print conn.execute(query).scalar()

    query = select(
        [exists(
            [test.c.id],
            and_(
                test.c.x == 'x',
                test.c.y == 'y'
                ),
            )],
        )
    print conn.execute(query).scalar()
finally:
    metadata.drop_all()

