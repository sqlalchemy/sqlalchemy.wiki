import sys
import os
import multiprocessing

from sqlalchemy import create_engine, Column, ForeignKey, String, BigInteger
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class SP(Base):
    __tablename__ = 'sp'
    id = Column(BigInteger(), primary_key=True)
    counter = Column(BigInteger())

class VH(Base):
    __tablename__ = 'vh'
    id = Column(BigInteger(), primary_key=True)
    sp_id = Column(BigInteger(), ForeignKey('sp.id'), nullable=True)
    sp = relationship('SP')


def db_connect():
    engine = create_engine('postgresql+psycopg2://user:pwd@localhost:5432/test', echo=False)

    session = sessionmaker(bind=engine)()
    return engine, session


def prepare():
    engine, session = db_connect()
    Base.metadata.create_all(engine)
    session.execute('DELETE FROM vh')
    session.execute('DELETE FROM sp')

    sp1 = SP(id=1, counter=20)
    session.add(sp1)
    vh1 = VH(id=1, sp_id=1)
    session.add(vh1)
    session.commit()


def run():
    engine, session = db_connect()

    vh = session.query(VH).filter(VH.id == 1).one()

    # this statement causes the problem
    sp= session.query(SP).filter(SP.id == vh.sp.id).with_for_update().one()

    # using this instead works: sp= session.query(SP).filter(SP.id == 1).with_for_update().one()

    counter = sp.counter
    print('pid {} | Counter {}'.format(os.getpid(), counter))
    session.execute('UPDATE sp SET counter={} WHERE id={}'.format(counter - 1, 1))
    session.commit()




if __name__ == '__main__':
    if sys.argv[1] == "prep":
        prepare()
    if sys.argv[1] == "run":
        jobs = []
        for i in range(20):
            p = multiprocessing.Process(target=run)
            p.start()
            jobs.append(p)


