import sqlalchemy as sa

query = """
CREATE SCHEMA __test;
SET search_path = __test, pg_catalog;
CREATE SEQUENCE table1_id_seq
    INCREMENT 1
    MINVALUE 1
    MAXVALUE 9223372036854775807
    START 1
    CACHE 1;

CREATE TABLE table1(
    id integer DEFAULT nextval('table1_id_seq'::regclass) PRIMARY KEY,
    payload varchar(100)
);
"""

engine = sa.create_engine('postgres://xxxx:xxxx@localhost/xxxx')
metadata = sa.BoundMetaData(engine)
# mark 1
engine.execute(query)

# mark 2
table1 = sa.Table('table1', metadata, schema='__test', autoload=True)
table1.insert().execute(payload='foo')