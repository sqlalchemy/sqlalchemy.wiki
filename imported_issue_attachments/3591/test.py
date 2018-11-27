#!/usr/bin/env python
from sqlalchemy import create_engine, Column, Integer;
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Thing(Base):
	__tablename__ = 'thing'
	id = Column(Integer, primary_key=True)

	value = Column(Integer)

class Replacement(Base):
	__tablename__ = 'replacement'
	old = Column(Integer, primary_key=True)
	new = Column(Integer)


# Set-up the database connection.
engine = create_engine("sqlite:////tmp/test.db")
session = sessionmaker(bind=engine)()

# Set-up the database.
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(engine)
session.add(Thing(id=1, value=1))
session.add(Thing(id=2, value=2))
session.add(Replacement(old=1, new=11))
session.add(Replacement(old=2, new=22))
session.commit()

# Update the 'value' entities from 'Thing' with new values from 'Replacement'.
selectQuery = session.query(Replacement.new).filter(
		Replacement.old == Thing.value).subquery()
session.query(Thing).update({ Thing.value: selectQuery },
		synchronize_session=False)
# This does not work. The error reported: sqlalchemy.exc.OperationalError: (pysqlite2.dbapi2.OperationalError) near "SELECT": syntax error [SQL: u'UPDATE thing SET value=SELECT replacement.new \nFROM replacement \nWHERE replacement.old = thing.value']
session.commit()

# Alternative, does not work because Sqlite does not support 'update from':
session.query(Thing).filter(Replacement.old == Thing.value).update({ Thing.value: Replacement.new }, synchronize_session=False)
session.commit()
# The error reported: sqlalchemy.exc.OperationalError: (pysqlite2.dbapi2.OperationalError) near "FROM": syntax error [SQL: u'UPDATE thing SET value=replacement.new FROM replacement WHERE replacement.old = thing.value']


