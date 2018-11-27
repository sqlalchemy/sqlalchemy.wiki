from os import environ

from sqlalchemy import (
    create_engine,
    MetaData,
    Column,
    Sequence,
    Index,
    ForeignKey
    )
from sqlalchemy.orm import sessionmaker, scoped_session, relationship, backref
from sqlalchemy.orm.query import Query as _Query
from sqlalchemy.orm.exc import MultipleResultsFound
from sqlalchemy.ext.declarative import declarative_base, declared_attr
from sqlalchemy.engine.url import make_url
from sqlalchemy.sql.expression import text
import sqlalchemy.dialects.postgresql as pg



SCHEMA = "test"
ENGINE_URL = make_url(environ["DB_DEFAULT"])


engine = create_engine(ENGINE_URL, convert_unicode=True, encoding="utf-8")
convention = {
    "ix": 'ix_%(column_0_label)s',
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(referred_table_name)s_%(column_0_name)s",
    "pk": "pk_%(table_name)s"
    }
metadata = MetaData(schema=SCHEMA, naming_convention=convention)


def camel_to_snakecase(s):
    return "".join(
        [f"_{c.lower()}" if c.isupper() else c for c in s]
        ).strip("_")


class BaseCustom(object):
    __table_args__ = {"schema": SCHEMA}

    @declared_attr
    def __tablename__(cls):
        return camel_to_snakecase(cls.__name__)


Base = declarative_base(metadata=metadata, cls=BaseCustom)


# Mixin for INTEGER surrogate primary key
# create_all() does not generate the Sequence unless metdata specified like:
# Sequence(f"sqk_{cls.__tablename__}", 1, 1, metadata=metadata)
class MixinIntKey(object):
    @declared_attr
    def key(cls):
        return Column(
            pg.INTEGER,
            Sequence(f"sqk_{cls.__tablename__}", 1, 1),
            nullable=False,
            primary_key=True
            )


# Mixin for tracking timestamp of row insertion
class MixinMetaTstz(object):
    @declared_attr
    def meta_tstz(cls):
        return Column(
            pg.TIMESTAMP(timezone=True),
            nullable=True,
            server_default=text("NOW()")
            )


class Employee(Base, MixinIntKey, MixinMetaTstz):
    id_employee = Column(pg.TEXT, nullable=False, unique=True) # natural key
    name_last = Column(pg.TEXT, nullable=False)
    name_middle = Column(pg.TEXT, nullable=True)
    name_first = Column(pg.TEXT, nullable=True)


class MixinFKEmployee(object):
    @declared_attr
    def key_employee(cls):
        return Column(
            "key_employee",
            pg.INTEGER,
            ForeignKey(
                "employee.key",
                onupdate="CASCADE",
                ondelete="RESTRICT"
                ),
            nullable=False
            )

    @declared_attr
    def employee(cls):
        return relationship(
            "Employee",
            backref=backref(f"{camel_to_snakecase(cls.__name__)}_employee")
            )


class EmployeeSuperior(Base, MixinIntKey, MixinFKEmployee, MixinMetaTstz):
    __table_args__ = (
        pg.ExcludeConstraint(
            ("key_employee", "="),
            ("effectivity", "&&")
            ),
        {"schema": SCHEMA}
        )

    key_superior = Column(
        pg.INTEGER,
        ForeignKey("employee.key", onupdate="CASCADE", ondelete="RESTRICT"),
        nullable=False
        )
    effectivity = Column(pg.DATERANGE, server_default=text("'[,)'"))


# Create database objects
def main():
    Base.metadata.create_all(bind=engine, checkfirst=True)


if __name__ == "__main__":
    main()
