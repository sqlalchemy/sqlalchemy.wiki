from sqlalchemy import select
from sqlalchemy.schema import Column, MetaData, Table
from sqlalchemy.types import Integer

def normalise_spacing(s):
    return " ".join(str(s).strip().split())

metadata = MetaData()
source_table = Table(
    "source_table",
    metadata,
    Column("aaaa", Integer()),
)
target_table = Table(
    "target_table",
    metadata,
    Column("xxxx", Integer()),
    Column("yyyy", Integer()),
)
query = target_table.insert().from_select(
    [target_table.c.xxxx, target_table.c.yyyy],
    select([source_table.c.aaaa, source_table.c.aaaa]),        
)
actual_query_text = """
INSERT INTO target_table (xxxx, yyyy)
SELECT source_table.aaaa
FROM source_table
"""
expected_query_text = """
INSERT INTO target_table (xxxx, yyyy)
SELECT source_table.aaaa, source_table.aaaa 
FROM source_table
"""

assert normalise_spacing(query) == normalise_spacing(expected_query_text)

