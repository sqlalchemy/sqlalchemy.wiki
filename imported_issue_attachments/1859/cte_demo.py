from sqlalchemy.ext.compiler import compiles
from sqlalchemy.sql.expression import FromClause

class CommonTableExpression(FromClause):
    """Represent the 'inside' of a common table 
    expression."""

    def __init__(self, name, colnames):
        self.name = name
        self.colnames = colnames

    def _populate_column_collection(self):
        self._columns.update(
            (name, column(name))
            for name in self.colnames
        )

    @classmethod
    def create(cls, name, colnames):
        target = CommonTableExpression(name, colnames)
        class ctx(object):
            def __enter__(self):
                return target
            def __exit__(self, *arg, **kw):
                pass
        return ctx()

class SelectFromCTE(FromClause):
    """Represent the 'outside' of the CTE.  
    
    Ultimately this would be integrated into Select 
    itself, since we just want a Select with an 
    extra clause on top.   "CommonTableExpression" objects
    would be pulled from the FROM clause
    and rendered on top.
    
    """
    def __init__(self, inner_thing, stmt):
        self.inner_thing = inner_thing
        self.stmt = stmt

    def _populate_column_collection(self):
        for name, c in zip(self.inner_thing.colnames, self.stmt.c):
            c._make_proxy(self, name)


@compiles(CommonTableExpression)
def _recur_inner_thing(element, compiler, **kw):
    return element.name

@compiles(SelectFromCTE)
def _recur_outer_thing(element, compiler, **kw):
    text = (
        "WITH RECURSIVE %s(%s) AS (\n"
        "%s\n"
        ")\n"
        "SELECT * FROM %s" % (
            element.inner_thing.name,
            ", ".join(element.inner_thing.colnames),
            compiler.process(element.stmt, **kw),
            element.inner_thing.name
        )
    )
    if kw.get('asfrom'):
        text = "(%s)" % text
    return text

if __name__ == '__main__':
    from sqlalchemy import select, Integer
    from sqlalchemy.sql.expression import table, column, FromClause, bindparam, literal_column

    groups = table('groups_recursive', column('id', Integer))
    groups_assoc = table('groups_recursive_parents__groups_recursive_children', 
                        column('parents_id'), column('children_id'))

    with CommonTableExpression.create("all_parents", ["id", "rank"]) as all_parents:
        rank = literal_column("rank")
        s = select([groups.c.id, column("1")]).\
                    where(groups.c.id==groups_assoc.c.parents_id).\
                    where(groups_assoc.c.children_id==bindparam("groupid")).\
                    union(
                        select([groups.c.id, rank + 1]).\
                            where(groups_assoc.c.children_id==all_parents.c.id).\
                            where(groups_assoc.c.parents_id==groups.c.id)
                    )

    all_parents = SelectFromCTE(all_parents, s)

    # take a look
    print all_parents

    # make sure cols line up, typing info is transferred, etc.
    assert all_parents.c.id.shares_lineage(s.c.id)
    assert isinstance(all_parents.c.id.type , Integer)


    print "\n-------------------------------------\n\n"
    from sqlalchemy.orm import Session, mapper

    class Group(object):
        pass

    mapper(Group, groups, primary_key=[groups.c.id])

    all_parents = all_parents.alias()

    q = Session().query(Group).join(all_parents, all_parents.c.id==Group.id)
    print q