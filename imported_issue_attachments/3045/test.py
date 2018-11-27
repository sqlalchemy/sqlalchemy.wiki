
from sqlalchemy import *

t = Table('test', MetaData())

expr = or_()

print("Expected: DELETE FROM test")
print("Got: " + str(t.delete(expr)))


