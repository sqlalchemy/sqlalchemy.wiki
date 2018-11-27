import gc
import tracemalloc

import sqlalchemy as sa
from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()


class Test(Base):
    __tablename__ = 'test'

    id = Column(Integer, primary_key=True)
    name = Column(String)


def create_session():
    engine = create_engine("postgresql://user:password@localhost:5432/test",
                           poolclass=sa.pool.NullPool)

    Base.metadata.create_all(engine)
    Session = sessionmaker()
    connection = engine.connect()
    Session.configure(bind=connection)  # once engine is available
    return Session()


def test():
    session = create_session()

    for _ in range(0, 5000):
        session.begin_nested()
        session.execute(
            sa.insert(Test).values(
                name='test'
            )
        )
        session.commit()

    session.commit()
    session.close()


tracemalloc.start()
gc.collect()
snapshot = tracemalloc.take_snapshot()

test()

gc.collect()
snapshot2 = tracemalloc.take_snapshot()
top_stats = snapshot2.compare_to(snapshot, 'lineno')

for stat in top_stats[:20]:
    print(stat)
# we can observe 5000 strings created between two snapshots
#(...)/python3.5/site-packages/sqlalchemy/engine/base.py:738: size=321 KiB (+321 KiB), count=5000 (+5000), average=66 B




