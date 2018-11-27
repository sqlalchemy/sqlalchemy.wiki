import sqlalchemy
from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.ext import declarative
from sqlalchemy import orm


Base = declarative.declarative_base()


class Association(Base):
    __tablename__ = 'association'
    parent_id = Column(Integer, ForeignKey('parent.id'), primary_key=True)
    child_id = Column(Integer, ForeignKey('child.id'), primary_key=True)
    extra_data = Column(String(50))
    child = orm.relationship("Child")


class Parent(Base):
    __tablename__ = 'parent'
    id = Column(Integer, primary_key=True)
    children = orm.relationship("Association")


class Child(Base):
    __tablename__ = 'child'
    id = Column(Integer, primary_key=True)
    name = Column(String(50))


engine = sqlalchemy.create_engine("mysql+mysqldb://localhost/bugtest")
Session = orm.sessionmaker()
Session.configure(bind=engine)
Base.metadata.create_all(engine)


def insert_data():
    session = Session()
    parent = Parent()
    association = Association(extra_data="bla")
    association.child = Child(name="John")
    parent.children.append(association)
    session.add(parent)
    session.commit()
    session.close()


def offending_update(session, parent):
    session.query(Child).filter(
        Association.parent_id == parent.id,
        Association.child_id == Child.id
    ).update({
        Child.name: "Doe",
    })

    pass


def trigger_bug(make_it_fail):
    session = Session()
    parent = session.query(Parent).all()[0]
    if make_it_fail:
        for asoc in parent.children:
            child = asoc.child
    offending_update(session, parent)

print "Insert data"
insert_data()

print "Update ok"
trigger_bug(False)

print "Update fails on 0.9.4"
trigger_bug(True)
