import uuid

from sqlalchemy import Integer, Column, create_engine, Table
from sqlalchemy import select, exists
from sqlalchemy.orm import Session
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy_utils import UUIDType


Base = declarative_base()

users = Table(
        'users', Base.metadata,
        Column('id', Integer, primary_key=True),
        Column('uuid', UUIDType, nullable=False, unique=True),
)


def main():
    engine = create_engine(
        'postgresql+psycopg2://test@localhost:5432/test',
        echo=True)
    Base.metadata.create_all(engine)

    session = Session(engine)

    conn = session.get_bind()
    uuid_ = uuid.uuid4()
    query = (
        select([exists().where(users.c.uuid == uuid_)])
    )
    conn.execute(query).scalar()

if __name__ == '__main__':
    main()
