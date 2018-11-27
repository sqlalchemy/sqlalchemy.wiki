import sqlalchemy
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Model(Base):
    __tablename__ = 'my_model'
    id = sqlalchemy.Column(sqlalchemy.Integer, primary_key=True)
    string = sqlalchemy.Column(sqlalchemy.String)


def main():
    engine = sqlalchemy.create_engine('sqlite://')
    session_maker = sqlalchemy.orm.sessionmaker(bind=engine)
    session = session_maker()
    Base.metadata.create_all(engine)

    model = Model(string='first value')

    session.add(model)
    session.commit()

    model.string = 'second value'

    session.add(model)
    session.commit()

    model = session.query(Model).one()
    model.string = 'third value'

    session.add(model)
    session.commit()


def before_flush(session, *_):
    for instance in session.new:
        print_attribute_changes('new', instance, 'string')
    for instance in session.dirty:
        print_attribute_changes('dirty', instance, 'string')


def print_attribute_changes(state, instance, attribute):
    print('Instance is {}. History for attribute "{}" is: {}'.format(
        state, attribute, get_attribute_history(instance, attribute)))


def get_attribute_history(instance, attribute_name):
    return sqlalchemy.orm.attributes.get_history(instance, attribute_name)


sqlalchemy.event.listen(sqlalchemy.orm.Session, 'before_flush', before_flush)


if __name__ == '__main__':
    main()
