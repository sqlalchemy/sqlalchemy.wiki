from uuid import uuid4

import sqlalchemy as sa
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Book(Base):
    __tablename__ = 'book'

    id = sa.Column(sa.Integer, primary_key=True)
    book_id = sa.Column(sa.String(36), nullable=False, unique=True)
    title = sa.Column(sa.String(128), nullable=False)

def main():
    engine = sa.create_engine('sqlite://')
    engine.echo = True
    Base.metadata.create_all(bind=engine)

    Session = sessionmaker(bind=engine)
    s = Session()

    book = Book(book_id=str(uuid4()), title='1984')
    s.add(book)
    s.commit()

    book.title = 'Harry Potter'
    s.commit()

if __name__ == '__main__':
    main()
