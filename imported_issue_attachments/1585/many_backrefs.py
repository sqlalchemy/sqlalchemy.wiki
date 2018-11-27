# Fails with Python-2.5.4 and SQLAlchemy-0.5.6

import sqlalchemy
import sqlalchemy.ext.declarative
import pprint

Base = sqlalchemy.ext.declarative.declarative_base(mapper = sqlalchemy.orm.mapper)

class Foo(Base):
    Id = sqlalchemy.Column( sqlalchemy.types.Integer, primary_key = True, autoincrement = True)
    objectType = sqlalchemy.Column( sqlalchemy.types.String(128), nullable = False)
    __tablename__ = 'Foo'
    __mapper_args__ = {'polymorphic_on': objectType, 'polymorphic_identity': __tablename__}


sqlalchemy.orm.class_mapper(Foo, compile = True)


class Bar(Foo):
    Id = sqlalchemy.Column(sqlalchemy.types.Integer, sqlalchemy.ForeignKey(Foo.Id), primary_key = True)
    __tablename__ = 'Bar'
    __mapper_args__ = {'inherit_condition': Id == Foo.Id, 'polymorphic_identity': __tablename__}
   
Foo.parentId = sqlalchemy.Column(sqlalchemy.types.Integer, sqlalchemy.ForeignKey(Bar.Id))
Foo.parent = sqlalchemy.orm.relation(
	Bar,
        backref = 'children',
	primaryjoin = Foo.parentId == Bar.Id,
	remote_side = Bar.Id,
	extension = [sqlalchemy.orm.interfaces.AttributeExtension()]
    )

sqlalchemy.orm.class_mapper(Foo, compile = True)

exs = Foo.parent.impl.extensions

pprint.pprint(exs)
# this will fail if extension in exs are multiplicated (set will have only one reference to a single extension)
assert len(exs) == len(set(exs))
