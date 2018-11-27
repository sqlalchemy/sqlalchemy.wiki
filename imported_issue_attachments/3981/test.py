#!/usr/bin/env python
import sqlalchemy
import sqlalchemy.ext.declarative
import sqlalchemy.orm
import sqlalchemy.types


class CompressedLargeBinary(sqlalchemy.types.TypeDecorator):
    impl = sqlalchemy.types.LargeBinary

    def bind_expression(self, bindvalue):
        # No compress function in SQLite but we'll never get here
        return sqlalchemy.func.compress(bindvalue, type_=self)

    def column_expression(self, col):
        # No uncompress function in SQLite but we'll never get here
        return sqlalchemy.func.uncompress(col, type_=self)


SometimesCompressedLargeBinary = sqlalchemy.types.LargeBinary().with_variant(CompressedLargeBinary(), "sqlite")

Base = sqlalchemy.ext.declarative.declarative_base()


class Foo(Base):
    __tablename__ = "foo"

    id = sqlalchemy.Column(sqlalchemy.Integer, nullable=False, primary_key=True)
    bar = sqlalchemy.Column("baz", SometimesCompressedLargeBinary, nullable=False)

    def __init__(self, bar):
        self.id = None
        self.bar = bar


def main():
    engine = sqlalchemy.create_engine('sqlite:///./file.db')
    connection = engine.connect()
    Session = sqlalchemy.orm.sessionmaker(bind=engine)
    session = Session()

    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    model = Foo("quux")
    session.add(model)
    session.commit()


if __name__ == "__main__":
    main()
