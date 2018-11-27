from sqlalchemy import *
engine = create_engine("sqlite:///:memory:")
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.ext.declarative import declarative_base
Base = declarative_base(bind=engine)
Session = sessionmaker(bind=engine)
from sqlalchemy.orm import relation

class twoD(Base):
    __tablename__ = 'twoD'
    id = Column(Integer, primary_key=True)
    x = Column(Integer)
    y = Column(Integer)

class threeD(Base):
    __tablename__ = 'threeD'
    __table_args__ = (ForeignKeyConstraint(('x', 'y',), (twoD.x, twoD.y,)), {})
    id = Column(Integer, primary_key=True)
    x = Column(Integer)
    y = Column(Integer)
    z = Column(Integer)
twoD.threeD = relation(threeD, backref="twoD")

class info(Base):
    __tablename__ = 'info'
    id = Column(Integer, primary_key=True)
    pos = Column(Integer, ForeignKey(threeD.id))
    type = Column(String)
threeD.info = relation(info, backref="threeD")

from sqlalchemy.sql.functions import count

# works
Session().query(twoD.x, twoD.y).join(info.threeD).join(threeD.twoD).add_column(count())
# used to work, not any more
Session().query(twoD.x, twoD.y, count()).join(info.threeD).join(threeD.twoD)
