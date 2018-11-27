from sqlalchemy import *

e = create_engine("postgresql://scott:tiger@localhost/test", echo=True)

c = e.connect()

trans = c.begin()

c.execute("CREATE SCHEMA mymainschema")
c.execute("CREATE SCHEMA secondaryschema")

c.execute("SET search_path TO public, mymainschema, secondaryschema")
c.execute("""
    CREATE TABLE secondaryschema.tableinsecondarychema (
        city_code VARCHAR(2) PRIMARY KEY
    )
""")

c.execute("""
CREATE TABLE mymainschema.myfirsttable
(
  name character varying(255),
  city_id character varying(255),
  CONSTRAINT myfirsttable_pkey PRIMARY KEY (name),
  CONSTRAINT fkdc7e8de5969fc80 FOREIGN KEY (city_id)
      REFERENCES secondaryschema.tableinsecondarychema (city_code) MATCH SIMPLE
      ON UPDATE NO ACTION ON DELETE NO ACTION
)
""")

c.execute("""
    CREATE TABLE mymainschema.foo (
        name VARCHAR(255),
        constraint xyz primary key (name),
        constraint qpr foreign key (name) references mymainschema.myfirsttable (name)
    )

""")
metadata = MetaData(bind=c, schema="mymainschema")

# maybe if the secondary were reflected first?
# if this is uncommented, still OK
#Table('tableinsecondarychema', metadata, schema='secondaryschema', autoload=True, postgresql_ignore_search_path=True)

# reflect from a third table ensure kwarg propagated
Table('foo', metadata, autoload=True, postgresql_ignore_search_path=True)

#metadata.reflect(postgresql_ignore_search_path=True)

# table is reflected
myfirsttable = metadata.tables['mymainschema.myfirsttable']

# schema name is correct
assert myfirsttable.schema == "mymainschema"

# secondary table also reflected OK
mysecondtable = metadata.tables['secondaryschema.tableinsecondarychema']

# schema is also correct
assert mysecondtable.schema == "secondaryschema"

# the city_id col refers to the city_code foreign key
assert myfirsttable.c.city_id.references(mysecondtable.c.city_code)