from elixir import *
from sqlalchemy.types import PickleType

LOCAL_SERVER="postgresql://..."
metadata.bind = LOCAL_SERVER
metadata.bind.echo = True


class FooPickle(Entity):
    f=Field(PickleType())

setup_all()
drop_all()
create_all()

data="foobar"
foo=FooPickle(f=data)
session.commit()
session.expunge_all()
foo2=session.query(FooPickle).one()
print("pickled value: ", foo2.f) #Raises unpickling error
