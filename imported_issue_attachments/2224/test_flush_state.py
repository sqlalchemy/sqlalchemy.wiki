"""test script demonstrating glitch in LazyLoader._load_for_state()"""
from sqlalchemy import create_engine, Column, Integer, Text, ForeignKey
from sqlalchemy.orm import Session, relationship
from sqlalchemy.ext.declarative import declarative_base

# NOTE: the parts below commented out with "###" are part
#       of the original schema where this error occurred.
#       their presence or absence has no effect on the error,
#       but I've left here in order to give some context
#       so the schema's structure makes a little more sense.

Base = declarative_base()

class Person(Base):
    __tablename__ = 'people'
    id = Column(Integer, primary_key=True)
    name =  Column(Text())
###    licenses = relationship("License",
###                    primaryjoin="Person.id == License.person_id",
###                    cascade="all,delete-orphan",
###                    )

    primary_license_id = Column(Integer, ForeignKey("licenses.id"))
    primary_license = relationship("License",
###                    primaryjoin="Person.primary_license_id == License.id",
                    cascade="all,delete-orphan",
                        # if delete-orphan is removed from above,
                        # error doesn't happen.
                    single_parent=True,
                    )

class License(Base):
    __tablename__ = 'licenses'
    id = Column(Integer, primary_key=True)
###    description = Column(Text())
###    person_id = Column(Integer, ForeignKey('people.id'))

engine = create_engine('sqlite://')
for name in [ "people", "licenses"]:
    Base.metadata.tables[name].create(engine)

session = Session(engine)
person = Person(name=u"Bob")
session.add(person)

session.flush() # if this is a commit, error doesn't happen.

person.name = u'Sue'
session.commit() # error happens during this flush
