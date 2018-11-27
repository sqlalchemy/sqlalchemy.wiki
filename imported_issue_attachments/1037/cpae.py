import testenv; testenv.configure_for_tests()
import operator
from sqlalchemy import *
from sqlalchemy import exc as sa_exc, util
from sqlalchemy.sql import compiler
from sqlalchemy.engine import default
from sqlalchemy.orm import *

from testlib import *
from testlib import engines
from testlib.fixtures import *

from sqlalchemy.orm.util import join, outerjoin, with_parent

class QueryTest(FixtureTest):
    keep_mappers = True
    keep_data = True


class ColumnPropertyAliasTest(QueryTest):
    """column_property does not map alias in func.count()"""
    
    keep_mappers = False

    def setup_mappers(self):
        pass

    def test_column_property_alias_eagerload(self):
        """test querying mappings that reference external columns or selectables."""
        
        mapper(User, users, properties={
            'addresses':relation(Address, backref='user', order_by=addresses.c.id),
            'concat': column_property((users.c.id * 2)),
            'count': column_property(select([func.count(addresses.c.id)], users.c.id==addresses.c.user_id).correlate(users).as_scalar().label('c'))
        })
        mapper(Address, addresses)
        mapper(Order, orders, properties={
            'address':relation(Address),  # m2o
        })

        sess = create_session()
        o = sess.query(Order).options(eagerload_all('address.user'),undefer('address.user.count'))
	o1 = o.get(1)
        self.assertEquals(o1.address.user.count, 1)


if __name__ == '__main__':
    testenv.main()
