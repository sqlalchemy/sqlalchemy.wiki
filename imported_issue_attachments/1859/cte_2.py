from sqlalchemy.sql import table, column, select, func

parts = table('parts',
    column('part'),
    column('sub_part'),
    column('quantity'),
)

included_parts = select([parts.c.sub_part, parts.c.part, parts.c.quantity]).\
                    where(parts.c.part=='our part').cte("included_parts", recursive=True)

incl_alias = included_parts.alias("pr")
parts_alias = parts.alias("p")
included_parts = included_parts.union(
    select([parts_alias.c.part, parts_alias.c.sub_part, parts_alias.c.quantity]).\
        where(parts_alias.c.part==incl_alias.c.sub_part)
    )

s = select([included_parts.c.sub_part, 
        func.sum(included_parts.c.quantity).label('total_quantity')]).\
        group_by(included_parts.c.sub_part)

print s
