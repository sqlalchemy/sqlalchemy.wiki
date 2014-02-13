from sqlalchemy.exceptions import ArgumentError
from sqlalchemy.orm import object_session, object_mapper
import sqlalchemy

def proc_hash(obj, data, mapper=None):
    """Update a mapped class with data from a Python nested hash/list structure."""

    if not mapper:
        mapper = object_mapper(obj)
    session = object_session(obj)

    for col in mapper.mapped_table.c:
        if not col.primary_key and data.has_key(col.name):
            setattr(obj, col.name, data[col.name])
    
    xx = [(a,b) for a,b in getattr(obj.mapper, '_Mapper__props').items() if isinstance(b, sqlalchemy.orm.properties.PropertyLoader)]    
    for rname,rel in xx:
        if data.has_key(rname) and data[rname] is not None:
            #pkey = mapper._pks_by_table[mapper.mapped_table]
            pkey = [c for c in mapper.mapped_table.columns if c.primary_key]
            lookup = {}
            dbdata = getattr(obj, rname)
            for subobj in dbdata:
                lookup[tuple(getattr(subobj, c.name) for c in pkey)] = subobj

            for row in data[rname]:
                # if any primary key columns are missing or None, create a new object
                if [1 for c in pkey if not row.get(c.name)]:
                    subobj = rel.mapper.class_()
                    dbdata.append(subobj)
                else:
                    subobj = lookup.pop(tuple(row[c.name] for c in pkey), None)
                    # if the row isn't found, this could be an attempted parameter tampering attack
                    if not subobj:
                        raise ArgumentError('%s row not found in database: %s' % (rname, str(row)))
                proc_hash(subobj, row, rel.mapper)

            for delobj in lookup.itervalues():
                session.delete(delobj)
