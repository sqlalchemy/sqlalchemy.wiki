from sqlalchemy import create_engine
engine = create_engine('sqlite:///test.db', echo=True)
from sqlalchemy.orm import sessionmaker
Session = sessionmaker(bind=engine)
s = Session()
s.execute("create temporary table foo (a)")
s.execute("insert into foo values (1)")
assert s.execute("select * from foo").scalar() == 1
s2 = Session()
# raises; we can't see the temporary table from another session
assert s2.execute("select * from foo").scalar() == 1
s.commit()
# raises; we can't even see the table after committing!
assert s.execute("select * from foo").scalar() == 1
