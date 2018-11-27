import sqlalchemy
from sqlalchemy import (
  Column,
  create_engine,
  Integer,
  String)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import sys

# 3.4.1 (default, May 19 2014, 13:08:55) 
# [GCC 4.2.1 Compatible Apple LLVM 5.1 (clang-503.0.40)]

# sys.version_info(major=3, minor=4, micro=1, releaselevel='final', serial=0)


assert sys.platform == 'darwin'
assert sqlalchemy.__version__ == '1.0.0'

engine = create_engine('sqlite:///:memory:')

Base = declarative_base()

class User(Base):
  __tablename__ = 'users'

  id = Column(Integer, primary_key=True)
  name = Column(String)
  fullname = Column(String)
  password = Column(String)

Base.metadata.create_all(engine)

ed_user = User(name='ed', fullname='Ed Jones', password='edspassword')

Session = sessionmaker()
Session.configure(bind=engine)
session = Session()

session.add(ed_user)

ed_user.name = 'Edwardo'
session.rollback()
try:
  assert ed_user.name == 'ed'
except AssertionError:
  print(ed_user.name)

# Output
#
# (sqla) Pomona % python test_rollback.py
# Edwardo
# (sqla) Pomona % 
