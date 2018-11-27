from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.ext.declarative import declarative_base

metadata = MetaData()
metadata.bind = 'sqlite://'

Base = declarative_base(metadata=metadata)
Session = sessionmaker()
session = Session()

parents_table = Table(
    'parents', Base.metadata,
    Column('parent_id', Integer, ForeignKey('persons.id')),
    Column('child_id', Integer, ForeignKey('persons.id'))
)

class Person(Base):
    __tablename__ = 'persons'
    id = Column(Integer, primary_key=True)
    name = Column(String(30))

metadata.create_all()

Person.parents = relation(Person, secondary=parents_table, backref="childs",
                          primaryjoin=parents_table.c.parent_id == Person.id,
                          secondaryjoin=parents_table.c.child_id == Person.id)

metadata.bind.echo = True
bart = Person(name="Bart")
homer = Person(name="Homer", parents=[bart])
session.add_all([bart, homer])
#session.commit() # uncommenting make the test work
bart.parents.append(homer)
session.commit()
session.expunge_all()

homer = session.query(Person).filter_by(name="Homer").one()
bart = session.query(Person).filter_by(name="Bart").one()

print "homer", homer.parents
print "bart", bart.parents
assert homer in bart.parents
assert bart in homer.parents

