Sometimes you have an existing schema that includes a foreign key column using the same name that makes the most sense for your mapper property.  Unfortunately, if you simply declare the column and mapper using the basic mapper pattern, you'll encounter an error similar to this:


    sqlalchemy.exceptions.UnmappedColumnError:
    Can't execute sync rule for destination column 'parent.child';
    mapper 'Mapper|Parent|parent' does not map this column.
    Try using an explicit `foreign_keys` collection which does not
    include this column (or use a viewonly=True relation).


If you instead include the child_fkey parameter to the mapper properties, you can create a mapper with the desired property name and it doesn't collide with the column name.

Implementation:

    #!python
    
    from sqlalchemy import *
    from sqlalchemy.orm import mapper, relation, create_session
    
    engine = create_engine('sqlite:///')
    metadata = MetaData()
    metadata.bind = engine
    
    parent_table = Table('parent', metadata,
    	Column('id', Integer, primary_key=True),
    	# the column name is 'child'
    	Column('child', Integer, ForeignKey('child.id')),
    	)
    	
    child_table = Table('child', metadata,
    	Column('id', Integer, primary_key=True),
    	)
    
    metadata.create_all()
    
    class Parent(object): pass
    
    class Child(object): pass
    
    mapper(Parent, parent_table,
    	properties=dict(
    		# the relation is also called "child"
    		# use child_fkey to work around the name conflict
    		child_fkey=parent_table.c.child,
    		child=relation(Child),
    		),
    	allow_column_override=True,
    	)
    
    mapper(Child, child_table)
    
    parent = Parent()
    parent.id=1
    child = Child()
    child.id=1
    parent.child = child
    
    session=create_session(bind=engine)
    session.save(parent)
    session.save(child)
    session.flush()


Note that the property name 'child_fkey' could have been anything.  The mere fact that parent_table.c.child is explicitly defined a property will prevent sqlalchemy from attempting to assign a property of the name 'child'.

-- Contributed by jaraco(Jason R. Coombs) with help from zzzeek