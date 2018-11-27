from sqlalchemy import Table, Column, MetaData, String

meta1 = MetaData('sqlite:///test.db')
table1 = Table('category', meta1, Column('name', String(30), primary_key=True))
meta1.create_all()

meta2 = MetaData(meta1.bind)
table2 = Table('category', meta2, autoload=True)
meta2.create_all()
meta2.drop_all()
meta2.create_all()

