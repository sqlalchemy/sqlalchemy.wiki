## Server Side Symmetric Encrtyption

This example illustrates a round trip using MySQL AES_ENCRYPT and AES_DECRYPT functions using the ORM.  

https://dev.mysql.com/doc/refman/8.0/en/encryption-functions.html#function_aes-encrypt

Note this is using the MySQL form of the functions which allows for an additional "init_vector" argument.  For the MariaDB version of the functions, remove the "init_vector" portion.

For an example using client side encryption functions, see [SymmetricEncryptionClientSide](SymmetricEncryptionClientSide).

```python

import os

from sqlalchemy import cast
from sqlalchemy import Column
from sqlalchemy import create_engine
from sqlalchemy import event
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import LargeBinary
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.dialects.mysql import TINYBLOB
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import column_property
from sqlalchemy.orm import Session

Base = declarative_base()

my_key = "some key"


class A(Base):
    __tablename__ = "a"

    id = Column(Integer, primary_key=True)
    enc_data = Column(LargeBinary)
    init_vector = Column(TINYBLOB)

    data = column_property(
        cast(
            func.aes_decrypt(
                enc_data, func.unhex(func.sha2(my_key, 512)), init_vector
            ),
            CHAR(charset="utf8"),
        )
    )


@event.listens_for(A.data, "set")
def set_a_data(target, value, oldvalue, initiator):
    if target.init_vector is None:
        target.init_vector = os.urandom(16)

    target.enc_data = func.aes_encrypt(
        value, func.unhex(func.sha2(my_key, 512)), target.init_vector
    )


e = create_engine("mysql://scott:tiger@mysql57/test", echo="debug")
Base.metadata.drop_all(e)
Base.metadata.create_all(e)

s = Session(e)

a1 = A()

a1.data = "my data"

s.add(a1)
s.commit()

print(s.query(A.data).filter(A.data == "my data").all())
````
