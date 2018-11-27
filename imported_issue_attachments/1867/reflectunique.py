from sqlalchemy import *
from sqlalchemy.orm import *

engine = create_engine('oracle://scott:tiger@localhost:1521/xe',echo=False)
metadata = MetaData(engine)
Session = sessionmaker(bind=engine)
session = Session()

order_table = Table("sometable", metadata,
    Column("id_a", Unicode(255), primary_key=True),
    Column("id_b", Unicode(255), primary_key=True, unique=True)
)


metadata.create_all()

metadata.clear()

metadata.reflect()

for con in metadata.tables['sometable'].constraints | metadata.tables['sometable'].indexes:
    print "type: %s" % type(con).__name__
    print "name: %s"% con.name
    print "columns: %r\n" % [c.name for c in con.columns]


res = engine.execute("""
        SELECT a.index_name, a.column_name, b.uniqueness
        FROM ALL_IND_COLUMNS a, 
        ALL_INDEXES b 
        WHERE
            a.index_name = b.index_name
            AND a.table_owner = b.table_owner
            AND a.table_name = b.table_name
        
        AND a.table_name = 'SOMETABLE'
        ORDER BY a.index_name, a.column_position""").fetchall()

print "\n".join([r.__repr__() for r in res])

