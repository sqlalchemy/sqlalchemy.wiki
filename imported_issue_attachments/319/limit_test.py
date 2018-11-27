from sqlalchemy import *

engine = create_engine('sqlite://', echo=True)
metadata = BoundMetaData(engine)

stats_table = Table('stats', metadata,
            Column('stats_id', Integer, primary_key=True),
            Column('downloads', Integer))

users_table = Table('users', metadata, 
            Column('user_id', Integer, primary_key=True),
            Column('name', String(10)), 
            Column('stats_id', Integer, ForeignKey('stats.stats_id')))

metadata.create_all()

class User(object):
    def __init__(self, name, stats):
        self.name, self.stats = name, stats
    def __repr__(self):
        return "<%s %d>" % (self.name, self.stats.downloads)

class Stats(object):
    def __init__(self, downloads):
        self.downloads = downloads

mapper(Stats, stats_table)
mapper(User, users_table, properties = {
    'stats': relation(Stats, lazy=False, cascade='all, delete-orphan')
    })

session = create_session(bind_to=engine)

for name, downloads in (('bob', 9), ('john', 2), ('mike', 4), ('alex', 1)):
    u = User(name, Stats(downloads=downloads))
    session.save(u)
session.flush()

print session.query(User).select(order_by = Stats.c.downloads)

# alex 1 is not printed...
print session.query(User).select(order_by = [Stats.c.downloads], limit=3)

