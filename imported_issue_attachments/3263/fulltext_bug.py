from sqlalchemy import create_engine, Column, Integer, Text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# I don't know whether the bug is specific to mysql+mysqlconnector,
# but it requires a backend that supports FullText searches (i.e. not sqlite).
engine = create_engine('mysql+mysqlconnector://<username>:<password>@<host>/<test database>', echo=True)

Base = declarative_base()

class Book(Base):
    __tablename__ = 'book'
    id = Column(Integer, primary_key=True)
    title = Column(Text)

Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

session = Session()
bookshelf = [
    Book(title="The Art of Computer Programming"),
    Book(title="Essential SQLAlchemy"),
    Book(title="Python in Practice"),
    Book(title="Database Modeling and Design"),
    Book(title="Geez, Why all these Examples?"),
    Book(title="Because the FullText Search Result"),
    Book(title="Has Gotta be Bigger Than Two")
    ]
session.add_all(bookshelf)
session.commit()
# All's well so far ...

# Add a FullText index (available on InnoDB since MySQL 5.6)
try:
    session.execute("ALTER TABLE book ADD FULLTEXT(title);")  # FIXME
except:
    print("But it was just a wee warning!")

# Proove that there is a real valued score known to SQLAlchemy
# One of the book titles is a closer match to the following two titles
score = Book.title.match('Practice Computer Programming Essentials').label('score')
result = session.query(Book).order_by(score.desc()).first()
print("\nBest match:")
print(result.__dict__)
score = Book.title.match('Practice Python Programming Essentials').label('score')
result = session.query(Book).order_by(score.desc()).first()
print("\nBest match:")
print(result.__dict__)
print()

# Attempt to query for the score.
# It will throw a ValueError when the score cannot be cast as a boolean.
score = Book.title.match('Art Computer Programming').label('score')
try:
    result = session.query(Book, score).all()  # FIXME
except ValueError:
    print("I don't want to be a boole.")
