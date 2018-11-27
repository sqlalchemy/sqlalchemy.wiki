from sqlalchemy import *
from sqlalchemy.orm import mapper, relation, sessionmaker


engine = create_engine('oracle://tiger:scott@localhost', echo=False)
metadata = MetaData(engine)


class User(object): pass
class Address(object): pass
class AddressType(object): pass

def setup():
    roles = Table('roles', metadata,
            Column('id', Integer, primary_key=True),
            Column('descr', String(30), nullable=False),
            Column('user_id', None, ForeignKey('users.id')),
            )
    users = Table('users', metadata,
            Column('id', Integer, primary_key=True),
            Column('name', String(30), nullable=False),
            )
    address_types = Table('address_types', metadata,
            Column('id', Integer, primary_key=True),
            Column('name', String(30), nullable=False),
            )
    addresses = Table('addresses', metadata,
            Column('id', Integer, primary_key=True),
            Column('user_id', None, ForeignKey('users.id')),
            Column('address_type_id', Integer, ForeignKey('address_types.id')),
            Column('email_address', String(50), nullable=False))
    uroles = users.join(roles)

    mapper(AddressType, address_types)
    mapper(Address, addresses, properties={
        'address_type': relation(AddressType, lazy=False),
        })
    mapper(User, uroles, properties={
        'addresses': relation(Address, backref="user", lazy=False)
        })


    metadata.drop_all()
    metadata.create_all()

    address_types.insert().execute(
         dict(id=1, name='Work'),
         dict(id=2, name='Home'),
         )
    users.insert().execute(
         dict(id=44, name='Bob'),
         )
    addresses.insert().execute(
         dict(id=1, user_id=44, email_address='hello@world.com', address_type_id=1),
         )
    roles.insert().execute(
         dict(id=1, user_id=44, descr='CEO'),
         dict(id=2, user_id=44, descr='CAO'),
         )


def test():
    Session = sessionmaker(bind=engine, autoflush=True, transactional=True)
    session = Session()

    qry = session.query(User)
    bob = qry.filter_by(id=44).first()
    assert bob.name = 'Bob'
    assert bob.addresses[0].address_type.name == 'Work'


if __name__ == '__main__':
    setup()
    test()
