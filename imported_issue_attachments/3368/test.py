import sqlalchemy
import sqlalchemy.orm
from sqlalchemy import Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()

class A(Base):
    __tablename__ = 'as'

    id = Column(Integer, primary_key=True)
    common_column = Column(String, nullable=False, unique=True)

class B(Base):
    __tablename__ = 'bs'

    id = Column(Integer, primary_key=True, autoincrement=True)
    common_column = Column(String, nullable=True)

    a = relationship(
        A,
        primaryjoin=common_column == A.common_column,
        foreign_keys=[common_column],
    )

if __name__ == '__main__':
    engine = sqlalchemy.create_engine(
        'postgresql://test:test@localhost/test',
    )

    A.metadata.create_all(bind=engine)

    Session = sqlalchemy.orm.sessionmaker(
        bind=engine
    )

    session = Session()

    b1 = B()
    session.add(b1)
    session.flush()

    # This line will fail
    print b1.a
