import os, uuid
import transaction
from sqlalchemy import create_engine
from sqlalchemy.orm import mapper, sessionmaker
from sqlalchemy import Table, Column, MetaData, ForeignKey
from sqlalchemy.types import Integer, Unicode, TypeDecorator, CHAR
from sqlalchemy.dialects.postgresql import UUID


class GUID(TypeDecorator):
    """Platform-independent GUID type.

    Uses Postgresql's UUID type, otherwise uses
    CHAR(32), storing as stringified hex values.

    """
    impl = CHAR

    def load_dialect_impl(self, dialect):
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(UUID())
        else:
            return dialect.type_descriptor(CHAR(32))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        elif dialect.name == 'postgresql':
            return str(value)
        else:
            if not isinstance(value, uuid.UUID):
                return "%x" % uuid.UUID(value)
            else:
                # hexstring
                return "%x" % value

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        else:
            try:
                return uuid.UUID(value)
            except ValueError:
                raise ValueError('badly formed hexadecimal UUID string: ' + value)



SITE_ROOT = os.path.dirname(os.path.realpath(__file__))
engine = create_engine('sqlite:///' + os.path.join(SITE_ROOT) + '/hello.db')

metadata = MetaData()
hello_table = Table('hello', metadata,
    Column('id', GUID(), primary_key=True),
    Column('data', Unicode(255)),
)

class Hello(object):
    def __init__(self, id, data):
        self.id = id
        self.data = data


mapper(Hello, hello_table)

metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()

hello = Hello(uuid.UUID('013c932a7dfb42cabe5e4e6bcd7d98b7'), u'hello')
session.add(hello)
session.flush()

print 'hello.id before transaction.commit(): ' + str(hello.id)

transaction.commit()

print 'querying after transaction.commit(): ' + session.query(Hello).first().id
