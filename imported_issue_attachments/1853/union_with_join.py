from sqlalchemy import Table, Column, Integer, String, MetaData, ForeignKey
from sqlalchemy import create_engine
from sqlalchemy.orm import mapper
from sqlalchemy.orm import aliased
from sqlalchemy.orm import sessionmaker
engine = create_engine('sqlite:///:memory:', echo=True)

##setup
metadata = MetaData()
users_table = Table('users', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String),
)
metadata.create_all(engine) 
class User(object):
    pass

mapper(User, users_table) 

Session = sessionmaker(bind=engine)
session = Session()

## This works as expected
first = session.query(User)
second = session.query(User)

unioned = first.union(second)

subquery = session.query(User.id).subquery()
join = (subquery, subquery.c.id == User.id)
joined = unioned.outerjoin(join) 


## However this fails in 0.62 but passes in 0.58
first = session.query(User.id)
second = session.query(User.id)

unioned = first.union(second)

subquery = session.query(User.id).subquery()

join = (subquery, subquery.c.id == User.id)
joined = unioned.outerjoin(join) 

print joined

## Expected Result

##SELECT anon_1.id AS anon_1_id 
##FROM (SELECT test_users.id AS id 
##FROM test_users UNION SELECT test_users.id AS id 
##FROM test_users) AS anon_1 LEFT OUTER JOIN (SELECT test_users.id AS id 
##FROM test_users) AS anon_2 ON anon_2.id = anon_1.id

## Error in 0.62

##  File "except_test.py", line 42, in <module>
##    joined = unioned.outerjoin(join) 
##  File "<string>", line 1, in <lambda>
##  File "/home/kindly/reformed/lib/python2.6/site-packages/SQLAlchemy-0.6.2-py2.6.egg/sqlalchemy/util.py", line 247, in go
##    return fn(*args, **kw) 
##  File "/home/kindly/reformed/lib/python2.6/site-packages/SQLAlchemy-0.6.2-py2.6.egg/sqlalchemy/orm/query.py", line 1101, in outerjoin
##    from_joinpoint=from_joinpoint)
##  File "<string>", line 1, in <lambda>
##  File "/home/kindly/reformed/lib/python2.6/site-packages/SQLAlchemy-0.6.2-py2.6.egg/sqlalchemy/orm/query.py", line 52, in generate
##    fn(self, *args[1:], **kw)
##  File "/home/kindly/reformed/lib/python2.6/site-packages/SQLAlchemy-0.6.2-py2.6.egg/sqlalchemy/orm/query.py", line 1191, in _join
##    outerjoin, create_aliases, prop)
##  File "/home/kindly/reformed/lib/python2.6/site-packages/SQLAlchemy-0.6.2-py2.6.egg/sqlalchemy/orm/query.py", line 1305, in _join_left_to_right
##    left_selectable)
##  File "/home/kindly/reformed/lib/python2.6/site-packages/SQLAlchemy-0.6.2-py2.6.egg/sqlalchemy/sql/util.py", line 49, in find_join_source
##    selectables = list(expression._from_objects(join_to))
##  File "/home/kindly/reformed/lib/python2.6/site-packages/SQLAlchemy-0.6.2-py2.6.egg/sqlalchemy/sql/expression.py", line 915, in _from_objects
##    return itertools.chain(*[element._from_objects for element in elements])
##AttributeError: 'NoneType' object has no attribute '_from_objects'


