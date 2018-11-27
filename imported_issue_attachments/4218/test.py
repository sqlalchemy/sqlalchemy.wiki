import sqlalchemy
import sqlalchemy.orm

engine = sqlalchemy.create_engine(
    # Replace with appropriate test DB information.
    # No tables are needed.
    "postgresql://encircle:encircle@localhost:5432/encircle",
)

Session = sqlalchemy.orm.sessionmaker(bind=engine)

session = Session()

try:
    # This next statement causes a DB error.
    # Any statement that causes a DB error seems to work as well (failing a null/fk constraint, for example).
    session.execute("HELLO!")
except Exception as e:
    print(e)

# I'd expect this to return false based on the documentation of is_active: http://docs.sqlalchemy.org/en/latest/orm/session_api.html#sqlalchemy.orm.session.Session.is_active
if session.is_active:
    # This would be some kind of finalization code.
    session.execute("SELECT 1")
