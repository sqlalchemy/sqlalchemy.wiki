import sqlalchemy
import sqlalchemy.ext.declarative

Base = sqlalchemy.ext.declarative.declarative_base(mapper = sqlalchemy.orm.mapper)

engine = sqlalchemy.create_engine('sqlite:///:memory:', echo = False)

session = sqlalchemy.orm.scoped_session(
    sqlalchemy.orm.sessionmaker(
        bind = engine,
        autocommit = False,
    )
)

Base.metadata.bind = engine

class AttrEx(sqlalchemy.orm.interfaces.AttributeExtension):
    def set(self, state, value, oldvalue, initiator):
	for o in session.query(Foo):
		pass
    	return value

class Foo(Base):
    Id = sqlalchemy.Column( sqlalchemy.types.Integer, primary_key=True, autoincrement=True)
    __tablename__ = 'foo'

class Bar(Base):
    Id = sqlalchemy.Column(sqlalchemy.types.Integer, sqlalchemy.ForeignKey(Foo.Id), primary_key=True)
    someAttr = sqlalchemy.orm.column_property(sqlalchemy.Column(sqlalchemy.types.Integer), extension = AttrEx())
    __tablename__ = 'bar'
   
Base.metadata.create_all()

a = Bar()
session.add(a)
a.someAttr = 5
assert a.someAttr == 5
session.commit()
assert a.someAttr == 5
