#!/usr/bin/env python3.2
# -*- coding: utf-8 -*-

#
#   Testcase for bug #2260 of SQLAlchemy
#

"""

### Versions ###
OS: Tested both on MacOSX 10.7.2 and Ubuntu Server Natty 64 bits
Python: Python 3.2.1
SQLAlchemy: 0.7.2
MySQL: 5.5.12
MySQL Python Driver/Connector: OurSQL 0.9.2

### MySQL Tables ###

## Table users

CREATE TABLE `users` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `login` varchar(25) CHARACTER SET latin1 NOT NULL,
  `name` varchar(50) CHARACTER SET latin1 NOT NULL,
  `passwd` varchar(100) CHARACTER SET latin1 NOT NULL,
  `email` varchar(100) CHARACTER SET latin1 DEFAULT NULL,
  `atype` enum('admin','extaudit','intaudit','manager','receptor') DEFAULT NULL,
  `active` tinyint(1) NOT NULL DEFAULT '1',
  `customers_id` int(10) unsigned DEFAULT NULL,
  `last_login` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `users_index_login` (`login`),
  KEY `fk_users_customers1` (`customers_id`),
  CONSTRAINT `fk_users_customers1` FOREIGN KEY (`customers_id`) REFERENCES `customers` (`id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8

## Table customers

CREATE TABLE `customers` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `name` varchar(100) CHARACTER SET latin1 NOT NULL,
  `doc` varchar(25) CHARACTER SET latin1 NOT NULL,
  `email` varchar(100) CHARACTER SET latin1 DEFAULT NULL,
  `active` tinyint(1) DEFAULT '1',
  PRIMARY KEY (`id`),
  UNIQUE KEY `customers_index_name` (`name`),
  UNIQUE KEY `customers_index_doc` (`doc`)
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8

"""

from sqlalchemy import *
from sqlalchemy import dialects
from sqlalchemy import sql
from sqlalchemy.ext.sqlsoup import SqlSoup
from sqlalchemy.sql.expression import *

engine = create_engine("mysql+oursql://####:#####@#########/######", echo=True, pool_recycle=3600, pool_timeout=30, pool_size=20)
metadata = MetaData(engine)
db = SqlSoup(metadata)

db.users.relate('customer', db.customers)

# The user with id 4 has a customers_id = 1 (customers_id is a FK for db.customers.id @ MySQL)
userWithCustomer = db.users.get(4)

# Now lets fetch the customer object (or any property of the object), and the error comes.
print(userWithCustomer.customer)


"""
### The error output ###

ymac:samanual yg$ ./sanw.py 
2011-08-20 16:14:32,330 INFO sqlalchemy.engine.base.Engine SELECT DATABASE()
2011-08-20 16:14:32,330 INFO sqlalchemy.engine.base.Engine ()
2011-08-20 16:14:33,771 INFO sqlalchemy.engine.base.Engine SHOW VARIABLES LIKE 'lower_case_table_names'
2011-08-20 16:14:33,771 INFO sqlalchemy.engine.base.Engine ()
2011-08-20 16:14:33,953 INFO sqlalchemy.engine.base.Engine SHOW COLLATION
2011-08-20 16:14:33,953 INFO sqlalchemy.engine.base.Engine ()
2011-08-20 16:14:34,462 INFO sqlalchemy.engine.base.Engine SHOW VARIABLES LIKE 'sql_mode'
2011-08-20 16:14:34,463 INFO sqlalchemy.engine.base.Engine ()
2011-08-20 16:14:34,661 INFO sqlalchemy.engine.base.Engine SHOW CREATE TABLE `users`
2011-08-20 16:14:34,661 INFO sqlalchemy.engine.base.Engine ()
2011-08-20 16:14:34,831 INFO sqlalchemy.engine.base.Engine SHOW CREATE TABLE `customers`
2011-08-20 16:14:34,832 INFO sqlalchemy.engine.base.Engine ()
2011-08-20 16:14:35,178 INFO sqlalchemy.engine.base.Engine BEGIN (implicit)
2011-08-20 16:14:35,345 INFO sqlalchemy.engine.base.Engine SELECT users.id AS users_id, users.login AS users_login, users.name AS users_name, users.passwd AS users_passwd, users.email AS users_email, users.atype AS users_atype, users.active AS users_active, users.customers_id AS users_customers_id, users.last_login AS users_last_login 
FROM users 
WHERE users.id = ?
2011-08-20 16:14:35,345 INFO sqlalchemy.engine.base.Engine (4,)
2011-08-20 16:14:35,854 INFO sqlalchemy.engine.base.Engine SELECT customers.id AS customers_id, customers.name AS customers_name, customers.doc AS customers_doc, customers.email AS customers_email, customers.active AS customers_active 
FROM customers 
WHERE customers.id = ?
2011-08-20 16:14:35,855 INFO sqlalchemy.engine.base.Engine (1,)
Traceback (most recent call last):
  File "/Library/Frameworks/Python.framework/Versions/3.2/lib/python3.2/site-packages/SQLAlchemy-0.7.2-py3.2.egg/sqlalchemy/ext/sqlsoup.py", line 474, in _compare
    t2 = [getattr(o, k) for k in L]
  File "/Library/Frameworks/Python.framework/Versions/3.2/lib/python3.2/site-packages/SQLAlchemy-0.7.2-py3.2.egg/sqlalchemy/ext/sqlsoup.py", line 474, in <listcomp>
    t2 = [getattr(o, k) for k in L]
AttributeError: 'symbol' object has no attribute 'active'

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "./sanw.py", line 20, in <module>
    print(userWithCustomer.customer)
  File "/Library/Frameworks/Python.framework/Versions/3.2/lib/python3.2/site-packages/SQLAlchemy-0.7.2-py3.2.egg/sqlalchemy/orm/attributes.py", line 168, in __get__
    return self.impl.get(instance_state(instance),dict_)
  File "/Library/Frameworks/Python.framework/Versions/3.2/lib/python3.2/site-packages/SQLAlchemy-0.7.2-py3.2.egg/sqlalchemy/orm/attributes.py", line 424, in get
    if value in (PASSIVE_NO_RESULT, NEVER_SET):
  File "/Library/Frameworks/Python.framework/Versions/3.2/lib/python3.2/site-packages/SQLAlchemy-0.7.2-py3.2.egg/sqlalchemy/ext/sqlsoup.py", line 487, in __eq__
    t1, t2 = _compare(self, o)
  File "/Library/Frameworks/Python.framework/Versions/3.2/lib/python3.2/site-packages/SQLAlchemy-0.7.2-py3.2.egg/sqlalchemy/ext/sqlsoup.py", line 476, in _compare
    raise TypeError('unable to compare with %s' % o.__class__)
TypeError: unable to compare with <class 'sqlalchemy.util.langhelpers.symbol'>

"""