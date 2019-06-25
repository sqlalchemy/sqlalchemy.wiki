# FROM Linter

SQLAlchemy's behavior works such that the FROM list of a SELECT statement is usually implied:

    stmt = select([tablea]).where(tableb.c.col == 'foo')

The above `select()` doesn't say what the FROM clause is, but it will make one based on what's being SELECTed:

    SELECT tablea.x, tablea.y FROM tablea, tableb WHERE tableb.col = 'foo'

Above, the SELECT statement is going to return a cartesian product between tablea and tableb because there's no JOIN or WHERE clause that equates them.

This can be a problem!   So, what might happen eventually is a "linter", illustrated below, might be built in to warn about this kind of situation.   However, it's right here if you want to use it as a recipe!

```python
# from thread:
# https://groups.google.com/d/topic/sqlalchemy/z8cQJn5enZM/discussion
import collections
import itertools

from sqlalchemy import column
from sqlalchemy import select
from sqlalchemy import table
from sqlalchemy import util
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.sql import visitors
from sqlalchemy.sql.expression import Select


@compiles(Select)
def _lint_select(element, compiler, **kw):
    froms = set(element.froms)
    if not froms:
        return compiler.visit_select(element, **kw)
    edges = set()

    # find all "a <operator> b", add that as edges
    def visit_binary(binary_element):

        edges.update(
            itertools.product(
                binary_element.left._from_objects,
                binary_element.right._from_objects,
            )
        )

    # find all "a JOIN b", add "a" and "b" as froms
    def visit_join(join_element):
        if join_element in froms:
            froms.remove(join_element)
            froms.update((join_element.left, join_element.right))

    # unwrap "FromGrouping" objects, e.g. parentheized froms
    def visit_grouping(grouping_element):
        if grouping_element in froms:
            froms.remove(grouping_element)

            # the enclosed element will often be a JOIN.  The visitors.traverse
            # does a depth-first outside-in traversal so the next
            # call will be visit_join() of this element :)
            froms.add(grouping_element.element)

    visitors.traverse(
        element,
        {},
        {
            "binary": visit_binary,
            "join": visit_join,
            "grouping": visit_grouping,
        },
    )

    # take any element from the list of FROMS.
    # then traverse all the edges and ensure we can reach
    # all other FROMS
    start_with = froms.pop()
    the_rest = froms
    stack = collections.deque([start_with])
    while stack and the_rest:
        node = stack.popleft()
        the_rest.discard(node)
        for edge in list(edges):
            if edge not in edges:
                continue
            elif edge[0] is node:
                edges.remove(edge)
                stack.appendleft(edge[1])
            elif edge[1] is node:
                edges.remove(edge)
                stack.appendleft(edge[0])

    # FROMS left over?  boom
    if the_rest:
        util.warn(
            "for stmt %s FROM elements %s are not "
            "joined up to FROM element %r"
            % (
                id(element),  # defeat the warnings filter
                ", ".join('"%r"' % f for f in the_rest),
                start_with,
            )
        )
    return compiler.visit_select(element, **kw)

# everything from here below is demonstration / test. 
if __name__ == "__main__":

    a = table("a", column("x"))
    b = table("b", column("x"))
    c = table("c", column("x"))
    d = table("d", column("x"))
    
    print("-------------------------------------")
    print("everything is connected")
    print(
        select([a])
        .select_from(a.join(b, a.c.x == b.c.x))
        .select_from(c)
        .select_from(d)
        .where(d.c.x == b.c.x)
        .where(c.c.x == d.c.x)
        .where(c.c.x == 5)
    )

    print("-------------------------------------")
    print("disconnect between a,b, c,d")
    print(
        select([a])
        .select_from(a.join(b, a.c.x == b.c.x))
        .select_from(c)
        .select_from(d)
        .where(c.c.x == d.c.x)
        .where(c.c.x == 5)
    )

    print("-------------------------------------")
    print("c and d both disconnected")
    print(
        select([a])
        .select_from(a.join(b, a.c.x == b.c.x))
        .where(c.c.x == 5)
        .where(d.c.x == 10)
    )

    print("-------------------------------------")
    print("now connected")
    print(
        select([a])
        .select_from(a.join(b, a.c.x == b.c.x))
        .select_from(c.join(d, c.c.x == d.c.x))
        .where(c.c.x == b.c.x)
        .where(c.c.x == 5)
        .where(d.c.x == 10)
    )

    print("-----------------------------------")
    print("test disconnected subquery")
    subq = select([a]).where(a.c.x == b.c.x)
    stmt = select([c]).select_from(subq)
    print(stmt)

    print("-----------------------------------")
    print("now connect it")
    subq = select([a]).where(a.c.x == b.c.x).alias()
    stmt = select([c]).select_from(subq).where(c.c.x == subq.c.x)
    print(stmt)

    print("-----------------------------------")
    print("right nested join w/o issue")

    print(
        select([a]).select_from(
            a.join(b.join(c, b.c.x == c.c.x), a.c.x == b.c.x)
        )
    )

    print("-----------------------------------")
    print("right nested join with an issue")

    print(
        select([a])
        .select_from(a.join(b.join(c, b.c.x == c.c.x), a.c.x == b.c.x))
        .where(d.c.x == 5)
    )
```

Using the `@compiles` function above, all `Select` constructs will be run through the linter upon compilation.   Upon creating a SELECT where all FROM clauses aren't linked together:

`SAWarning: for stmt 140168298261024 FROM elements "Table('foos', MetaData(bind=None), Column('id', Integer(), table=<foos>, primary_key=True, nullable=False), Column('bar_id', Integer(), ForeignKey('bars.id'), table=<foos>), schema=None)" are not joined up to FROM element Table('bars', MetaData(bind=None), Column('id', Integer(), table=<bars>, primary_key=True, nullable=False), schema=None)`
