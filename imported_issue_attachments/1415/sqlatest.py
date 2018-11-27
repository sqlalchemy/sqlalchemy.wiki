from sqlalchemy.engine import create_engine
from sqlalchemy.schema import MetaData, Table, Column, ForeignKey
from sqlalchemy.types import Integer
from sqlalchemy.orm import mapper, relation, create_session
from sqlalchemy.sql import null

engine = create_engine("postgres://...")
metadata = MetaData(engine)

user = Table("user", metadata, 
             Column("id", Integer, nullable=False, primary_key=True),
             Column("fk", Integer, ForeignKey("public.user.id")),
             schema="public", useexisting=True, autoload=False)

class User(object):
    pass

mapper(User, user, properties={"ref": relation(User, uselist=False)})

metadata.create_all()

session = create_session()

print session.query(User).filter_by(ref=null()).all()

metadata.drop_all()
