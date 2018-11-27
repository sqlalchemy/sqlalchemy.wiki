from sqlalchemy import *

### sqlite run fine.
#engine = create_engine("sqlite:///:memory:", convert_unicode=True, encoding="iso-8859-1")


### firebird and postgres fail.
#engine = create_engine("firebird://user:password@host//test.fdb", convert_unicode=True, encoding="iso-8859-1")
engine = create_engine("postgres://user:password@host/test", convert_unicode=True, encoding="iso-8859-1")


metadata = MetaData(engine)
users1 = Table('users1', metadata, Column('name', Unicode(50)))
users2 = Table('users2', metadata, Column('name', Unicode(50)))
metadata.create_all()
users1.insert().execute(name=u'foo')
users2.insert().execute(name=u'bar')


s1 = users1.select()
s2 = users2.select()
myunion = s1.union(s2)

for row in s1.execute():
    print 'single', row, '<== unicode'

for row in myunion.execute():
    print 'union', row, '<== NOT unicode !!'
