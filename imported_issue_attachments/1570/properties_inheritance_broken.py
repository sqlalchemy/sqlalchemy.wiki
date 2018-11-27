# Fails with Python-2.5.4 and SQLAlchemy-0.5.6

import sqlalchemy
import sqlalchemy.ext.declarative

Base = sqlalchemy.ext.declarative.declarative_base(mapper=sqlalchemy.orm.mapper)

engine = sqlalchemy.create_engine('sqlite:///:memory:', echo=False)

session = sqlalchemy.orm.scoped_session(
	sqlalchemy.orm.sessionmaker(
		bind = engine,
		autocommit = False,
	)
)

Base.metadata.bind = engine

class Foo(Base):
    Id = sqlalchemy.Column( sqlalchemy.types.Integer, primary_key=True, autoincrement=True)
    objectType = sqlalchemy.Column( sqlalchemy.types.String(128), nullable=False)
    __tablename__ = 'foo'
    __mapper_args__ = {'polymorphic_on': objectType}

class Bar(Foo):
    Id = sqlalchemy.Column(sqlalchemy.types.Integer, sqlalchemy.ForeignKey(Foo.Id), primary_key=True)
    __tablename__ = 'bar'
    __mapper_args__ = {'inherit_condition': Id == Foo.Id, 'polymorphic_identity': 'Bar'}
   

Foo.attr = sqlalchemy.Column(sqlalchemy.types.Integer)

Base.metadata.create_all()


bar = Bar()
session.add(bar)

bar.attr = 5

print "PROPERTY bar.__class__.attr: %r" % (sqlalchemy.orm.class_mapper(bar.__class__).get_property('attr'))
assert bar.attr == 5
session.commit()
assert bar.attr == 5
print "EVERYTHING OK"
