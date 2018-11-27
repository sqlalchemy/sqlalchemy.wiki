import time
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

e = create_engine("sqlite:///test.db?timeout=5&isolation_level=EXCLUSIVE", echo=True)
Base = declarative_base()
Base.metadata.reflect(e)
print(Base.metadata.tables)
test = Base.metadata.tables['test']

S = sessionmaker(bind=e)
s = S()
print(s.query(test).all())
time.sleep(30)
print(s.query(test).all())
