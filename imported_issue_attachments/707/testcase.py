import sqlalchemy as sqa
import datetime


db = sqa.create_engine("sqlite://")
metadata = sqa.BoundMetaData(db)

#metadata.engine.echo = True # debug output

events_table = sqa.Table('events', metadata,
  sqa.Column('id', sqa.Integer, primary_key=True),
  sqa.Column('name', sqa.String(255)),
  sqa.Column('datetime', sqa.DateTime),
)
events_table.create()

i = events_table.insert()
name = "just-a-name"
i.execute(name = name, datetime = datetime.datetime(2007, 7, 26, 10, 23, 44))
i.execute(name = name, datetime = datetime.datetime(2007, 7, 26, 12, 43, 44))
i.execute(name = name, datetime = datetime.datetime(2007, 7, 26, 17, 23, 34))
i.execute(name = name, datetime = datetime.datetime(2007, 7, 26, 22, 54, 23))
i.execute(name = name, datetime = datetime.datetime(2007, 7, 26, 23, 00, 18))


date = "2007-07-26"
test1 = sqa.select(
           [events_table.c.datetime],
           (sqa.func.date(events_table.c.datetime) == date) &
           (events_table.c.name == name)
         ).execute().fetchone()
print "--"
print test1
print type(test1)
print type(test1[0])
print "-"
test2 = sqa.select(
           [sqa.func.max(events_table.c.datetime)],
           (sqa.func.date(events_table.c.datetime) == date) &
           (events_table.c.name == name)
         ).execute().fetchone()
print test2
print type(test2)
print type(test2[0])
