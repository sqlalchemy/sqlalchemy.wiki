Building off my previous example, here's the necessary snippet (and attached example) to remove relationships between multiple-relation tables:

First, we need to build the necessary relationships:

    Relationship.mapper.add_property('info_one', relation(Information.mapper,
     primaryjoin=rel_table.c.info_fk_one == info_table.c.pk))
    Relationship.mapper.add_property('info_two', relation(Information.mapper,
     primaryjoin=rel_table.c.info_fk_two == info_table.c.pk))
    
    Info2 = info_table.alias()
    Information.mapper.add_property('rels',
     relation(Relationship.mapper, primaryjoin=
        or_(Relationship.c.info_fk_one==Information.c.pk,
            Relationship.c.info_fk_two==Info2.c.pk)))


The first two are pretty standard, simply creating (explicitly stating the relationship) the necessary joins to create {{{RelationshipInstance.info_one}}}, and {{{RelationshipInstance.info_two}}}.  We then create a [Table Alias](http://www.sqlalchemy.org/docs/sqlconstruction.myt#sql_alias) for use in the next join.  This table alias allows us to establish multiple relationships between the two tables, as you can see by the specification of the primary join.  I draw your attention to the use of the {{{or_()}}} clause: without this clause, it attempts to find the corresponding Relationship objects where BOTH {{{info_fk_one}}} and {{{info_fk_two}}} match the {{{Information.pk}}} field.  By explicitly stating that it's an {{{or_()}}} clause we get a list of all the matching {{{Relationship}}} instances.

Now, to actually demonstrate removal of one of the relationships:

    info = Information.mapper.get(3)
    assert info.rels[0](0).rel_data == u'1-1:3'
    assert info.rels[1](1).rel_data == u'3-3:5'
    
    rel = Relationship.mapper.get(1)
    assert info.rels[0](0) == rel
    
    # Outputs: [u'3-3:5'](u'1-1:3',)
    print [for i in info.rels](i.rel_data)
    
    # This removes the referense to Info(3) from Rel(1)
    rel.info_two = None
    objectstore.get_session().commit()
    
    objectstore.refresh(info)
    
    # Outputs: [u'3-3:5'](u'3-3:5')
    print [for i in info.rels](i.rel_data)


We use our new {{{Information}}} join to examine our assumptions, first of all.  This verifies that the two entries that point at this {{{Information(3)}}} instance are {{{Relationship(1)}}} and {{{Relationship(3)}}}  We then clear, from {{{Relationship(1)}}} the {{{.info_two}}} property, which corresponds to the {{{Information(3)}}} instance by setting the mapped property to {{{None}}}.  We {{{.commit()}}} the changes, and {{{.refresh()}}} the {{{Information(3)}}} object.  Without doing this refresh, it will still show both {{{Relationship}}} objects in it's {{{.rels}}} list, but after the refresh it only shows, as it should, the {{{Relationship(3)}}} object.