from copy import deepcopy

from sqlalchemy import schema, orm, types


metadata = schema.MetaData()

test = schema.Table(
    'test', metadata,
    schema.Column('id', types.Integer, primary_key=True),
    schema.Column('x', types.String)
    )


class Test(object):
    def __init__(self, x):
        self.x = x

    def __getstate__(self):
        return {
            'id': self.id,
            'x': self.x
            }

    def __repr__(self):
        return "Test {id: %s, x: %s}" % (self.id, self.x)

test_mapper = orm.mapper(Test, test)
orm.compile_mappers()


obj = Test("test")
print 'obj:', obj

objcopy = deepcopy(obj)
print 'objcopy:', objcopy
