# SQLAlchemy default setting autoflush=True is not thread safe with SQLite.
# Please fix it or clearly document it.
# Submitted to SQLAlchemy ticket tracker on 21 March 2012
# by Varialus
import os, sys, threading, time
import sqlalchemy, sqlalchemy.ext.declarative, sqlalchemy.orm

Base = sqlalchemy.ext.declarative.declarative_base()

class MyTable(Base):
	__tablename__ = 'mytables'
	id = sqlalchemy.Column(sqlalchemy.Integer, primary_key=True)
	name = sqlalchemy.Column(sqlalchemy.String)
	def __init__(self, name):
		self.name = name
		def __repr__(self):
			return "<MyTable('%s'')>" % (self.name)
	
def main():
	if os.path.exists('mytable.db'):
		print("\nPlease move or delete ./mytable.db")
	else:
		sqlAlchemyEngine = sqlalchemy.create_engine("sqlite:///mytable.db", echo=False)
		Base.metadata.create_all(sqlAlchemyEngine)
		sqlAlchemyScopedSessionMaker = sqlalchemy.orm.scoped_session(sqlalchemy.orm.sessionmaker(bind=sqlAlchemyEngine), scopefunc=None)
		threading.Thread(target=initializeThreadOne, kwargs={"sqlAlchemyScopedSessionMaker":sqlAlchemyScopedSessionMaker}).start()
		time.sleep(1)
		threading.Thread(target=lockDatabaseThreadTwo, kwargs={"sqlAlchemyScopedSessionMaker":sqlAlchemyScopedSessionMaker}).start()
		time.sleep(1)
		threading.Thread(target=accessDatabaseWhileLockedThreadThree, kwargs={"sqlAlchemyScopedSessionMaker":sqlAlchemyScopedSessionMaker}).start()

def initializeThreadOne(sqlAlchemyScopedSessionMaker):
	sqlAlchemyThreadLocalSession = sqlAlchemyScopedSessionMaker()
	print("\nThread-1: My initial state.")
	for table in sqlAlchemyThreadLocalSession.query(MyTable).order_by(MyTable.id): 
		print(table.name)
	newTables = [MyTable(name = '1 Commit by Thread-1'), MyTable(name = '2 Commit by Thread-1')]
	sqlAlchemyThreadLocalSession.add_all(newTables)
	sqlAlchemyThreadLocalSession.commit()
	print("\nThread-1: My committed changes.")
	for table in sqlAlchemyThreadLocalSession.query(MyTable).order_by(MyTable.id): 
		print(table.name)
	time.sleep(3)

def lockDatabaseThreadTwo(sqlAlchemyScopedSessionMaker):
	sqlAlchemyThreadLocalSession = sqlAlchemyScopedSessionMaker()
	print("\nThread-2: My initial state.")
	for table in sqlAlchemyThreadLocalSession.query(MyTable).order_by(MyTable.id): 
		print(table.name)
	newTables = [MyTable(name = '1 Flush by Thread-2'), MyTable(name = '2 Flush by Thread-2')]
	sqlAlchemyThreadLocalSession.add_all(newTables)
	print("\nThread-2: Oops, I forgot to commit after autoflush.")
	for table in sqlAlchemyThreadLocalSession.query(MyTable).order_by(MyTable.id): 
		print(table.name)
	time.sleep(2)
	
def accessDatabaseWhileLockedThreadThree(sqlAlchemyScopedSessionMaker):
	sqlAlchemyThreadLocalSession = sqlAlchemyScopedSessionMaker()
	print("\nThread-3: My initial state.")
	for table in sqlAlchemyThreadLocalSession.query(MyTable).order_by(MyTable.id): 
		print(table.name)
	newTables = [MyTable(name = '1 Flush by Thread-3'), MyTable(name = '2 Flushed by Thread-3')]
	sqlAlchemyThreadLocalSession.add_all(newTables)
	print("\nThread-3: Wait for it...")
	for table in sqlAlchemyThreadLocalSession.query(MyTable).order_by(MyTable.id): 
		print(table.name)
	time.sleep(1)
	
if __name__ == "__main__":
	sys.exit(main())