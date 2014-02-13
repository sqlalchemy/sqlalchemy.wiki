## Note: this example uses some SQLAlchemy 0.1 patterns, and needs some small adjustments to work with 0.2 and beyond.
This is an extended example that creates the tables and some data in SQLite, walks through the vanilla SQL query, then creates both a SQLAlchemy tokenized SELECT query and utilizes mappers to perform the job automatically.

First, we create the tables:


    #!python
    info_table = Table('infos', engine,
    	Column('pk', Integer, primary_key=True),
    	Column('info', String))
    
    rel_table = Table('rels', engine,
    	Column('pk', Integer, primary_key=True),
    	Column('info_fk_one', Integer, ForeignKey(info_table.c.pk), nullable=False),
    	Column('info_fk_two', Integer, ForeignKey(info_table.c.pk), nullable=False),
    	Column('rel_data', String))


We have two tables, the `info_table` and the `rel_table`.  The `rel_table`, or Relationship Table, has two foreign keys pointing at the `info_table`.

Now, we need to insert some data:

    #!python
    info_table.insert().execute(
    	{'pk':1, 'info':'pk_1_data'},
    	{'pk':2, 'info':'pk_2_data'},
    	{'pk':3, 'info':'pk_3_data'},
    	{'pk':4, 'info':'pk_4_data'},
    	{'pk':5, 'info':'pk_5_data'})
    
    rel_table.insert().execute(
    	{'pk':1, 'info_fk_one':1, 'info_fk_two':3, 'rel_data':'1-1:3'},
    	{'pk':2, 'info_fk_one':2, 'info_fk_two':4, 'rel_data':'2-2:4'},
    	{'pk':3, 'info_fk_one':3, 'info_fk_two':5, 'rel_data':'3-3:5'})


Here is the query we are trying to run:


    #!python
    sql_result = engine.text("""
        SELECT rels_1.pk, infos_1.info, infos_2.info, rels_1.rel_data
        FROM rels AS rels_1, rels AS rels_2, infos AS infos_1, infos AS infos_2
    	WHERE rels_1.info_fk_one = infos_1.pk
    	      AND rels_2.info_fk_two = infos_2.pk
    		  AND rels_1.pk = rels_2.pk
             """).execute().fetchall()
    # Outputs:
    # [u'pk_1_data', u'pk_3_data', u'1-1:3'),
    #  (2, u'pk_2_data', u'pk_4_data', u'2-2:4'),
    #  (3, u'pk_3_data', u'pk_5_data', u'3-3:5')]((1,)


Or, we can do the same query like this:


    #!python
    # Here's the same query, but as using SQLAlchemy tokens
    info_t_2 = info_table.alias()
    sas_result = select(
    	# First select the columns we wish to see, which are the same as the ones in the above query.
    	[info_table.c.info, info_t_2.c.info, rel_table.c.rel_data](rel_table.c.pk,),
    	# Logically AND the following arguments together...
    	and_(
    		# Set the first relationship on our normal info_table
    		rel_table.c.info_fk_one == info_table.c.pk,
    		# Set the second relationship using the alias to tie together the second foreign key relation
    		rel_table.c.info_fk_two == info_t_2.c.pk)
    ).execute().fetchall()


Finally, if we wish to use mappers, we can create our classes, mappers, and create the two necessary properties to build the relationship:


    #!python
    class Information(object):
    	pass
    
    class Relationship(object):
    	pass
    
    # Create the basic mappers, with no frills or modifications
    Information.mapper = mapper(Information, info_table)
    Relationship.mapper = mapper(Relationship, rel_table)
    
    # Add the necessary properties
    Relationship.mapper.add_property('info_one', relation(Information.mapper, primaryjoin=rel_table.c.info_fk_one == info_table.c.pk))
    Relationship.mapper.add_property('info_two', relation(Information.mapper, primaryjoin=rel_table.c.info_fk_two == info_table.c.pk))
    
    # Pull all the matching records from the mapper
    map_result = Relationship.mapper.select()


All of the results we are looking for are now contained in each of the result objects:


    #!python
    # Output:
    # PK:  1  FKs:  1 3  Data:  1-1:3  Info One:  pk_1_data  Info Two:  pk_3_data
    # PK:  2  FKs:  2 4  Data:  2-2:4  Info One:  pk_2_data  Info Two:  pk_4_data
    # PK:  3  FKs:  3 5  Data:  3-3:5  Info One:  pk_3_data  Info Two:  pk_5_data
    for i in map_result:
    	print "PK: ", i.pk, " FKs: ", i.info_fk_one, i.info_fk_two, " Data: ", i.rel_data, " Info One: ", i.info_one.info, " Info Two: ", i.info_two.info
