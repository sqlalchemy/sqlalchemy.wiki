import sqlalchemy as sa
import sqlalchemy.orm as orm
import sqlalchemy.types as types

class Line(object):
    def __init__(self, start, end):
        self.start = start
        self.end = end

class Point(object):
    def __init__(self, x, y):
        self.x = x
        self.y = y
        
    def __composite_values__(self):
        return (self.x, self.y)
    
engine = sa.create_engine('sqlite:///:memory:')
metadata = sa.MetaData()
table = sa.Table('Line', metadata,
                  sa.Column('x1', types.Integer),
                  sa.Column('y1', types.Integer),
                  sa.Column('x2', types.Integer),
                  sa.Column('y2', types.Integer),
                  sa.PrimaryKeyConstraint('x1'))
orm.mapper(Line, table,
           properties = { 'start' : orm.composite(Point,
                                                  table.c.x1,
                                                  table.c.y1),
                          'end' : orm.composite(Point,
                                                table.c.x2,
                                                table.c.y2) }
           )

metadata.create_all(engine)
Session = orm.sessionmaker(autoflush=True)
Session.configure(bind=engine)
session = Session()

l = Line(Point(1, 1), Point(2,2))
session.save(l)
session.commit()

l.start = Point(2,1)
session.commit()
