from sqlalchemy.ext import declarative
from sqlalchemy import Column, Text, Integer, DateTime, create_engine, ForeignKey
from sqlalchemy.orm import scoped_session, sessionmaker, relationship


class Base(object):
    """Base for all models"""
    pass


Model = declarative.declarative_base(cls=Base)


class Person(Model):

    __tablename__ = 'persons'

    id = Column(Integer, primary_key=True)
    name = Column(Text)
    city_id = Column(Integer, ForeignKey('cities.id'))
    city = relationship('City',
                        primaryjoin='and_(City.id == Person.city_id, City.deleted_at == None)',
                        backref='people'
    )

class City(Model):

    __tablename__ = 'cities'

    id = Column(Integer, primary_key=True)
    name = Column(Text)
    deleted_at = Column(DateTime())
    # people backref from Person.


if __name__ == '__main__':
    engine = create_engine('postgresql+psycopg2://sqlalchemytest@localhost/sqlalchemytest', echo=True)
    connection = engine.connect()
    connection.execute("""
      CREATE TABLE persons (
        id serial primary key,
        name text,
        city_id integer
      );

      CREATE TABLE cities (
        id serial primary key,
        name text,
        deleted_at timestamp without time zone
      );
    """)
    connection.close()

    session = scoped_session(sessionmaker(bind=engine, autoflush=False))
    city = City(name='new york')
    session.add(city)
    session.commit()
    person = Person(name='Bob', city_id=city.id)
    session.add(person)
    session.commit()

    print city.people
