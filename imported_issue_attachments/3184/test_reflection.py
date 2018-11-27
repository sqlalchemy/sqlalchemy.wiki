#!/usr/bin/env python


from sqlalchemy import *


uris = {
    'mysql': 'mysql://nova:nova@localhost/nova',
    'postgresql': 'postgresql://nova:nova@localhost/nova',
    'sqlite': 'sqlite:///test.sqlite',
}


for name in ('mysql', 'postgresql', 'sqlite'):
    uri = uris[name]

    print
    print 'Connecting to', uri

    engine = create_engine(uri)
    conn = engine.connect()

    meta = MetaData()
    meta.bind = engine
    meta.reflect(conn)

    table = meta.tables.get('test_reflection')
    if table is not None:
        table.drop()

        meta = MetaData()
        meta.bind = engine
        meta.reflect(conn)

    table = Table('test_reflection', meta,
                  Column('id', Integer, primary_key=True, nullable=False),
                  Column('q', String(length=30)),
                  Column('r', String(length=30)),
                  Column('s', String(length=30)),
                  Index('test_i_1', 'q'),
                  Index('test_ui_1', 'r', unique=True),
                  UniqueConstraint('s', name='test_uc_1'),
                  mysql_engine='InnoDB',
                  mysql_charset='utf8')
    table.create()

    meta = MetaData()
    meta.bind = engine
    meta.reflect(conn)

    table = meta.tables['test_reflection']
    for i in table.indexes:
        print 'index', i
    for c in table.constraints:
        print 'constraint', c, c.name
