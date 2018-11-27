#http://www.python.org/doc/2.3.5/whatsnew/section-slices.html

from sqlalchemy import *

metadata = BoundMetaData('sqlite:///:memory:')
characters = Table('characters', metadata,
                   Column('name', Unicode(50), primary_key=True),
                   Column('str', Integer),
                   Column('int', Integer),
                   Column('wis', Integer),
                   Column('dex', Integer),
                   Column('con', Integer),
                   Column('cha', Integer))
characters.create()
characters.insert().execute(name='Hermione',str=11,int=18,wis=16,dex=15,con=14,cha=14)
row = characters.select().execute().fetchone()
print 'Entire row: ' + str(row)
print 'slice [2:5]: ' + str(row[2:5])
                   