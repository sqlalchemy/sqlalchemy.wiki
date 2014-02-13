
    #!python
    import sys
    from sqlalchemy import *
    
    # This example demonstrates 'A-B-C' many to many joins, where 'B' acts as a
    # connector class defining the relationship between 'A' and 'C'.  From the
    # docs, the example this is based off is the User, UserKeywords, Keyword
    # set of classes.
    #
    # In this case, we use the 'info_table' as our primary table, a 'rel_table'
    # to hold the relationships between the 'info_table' and the 'data_table'
    # which holds some bits of data we're associating with particular entries
    # in the 'info_table'.
    #
    # We'll start by defining the classes and placing some data in them in
    # very straightforward limited SA syntax, then demonstrate in plain SQL
    # exactly what type of query we're trying to emulate, raise it up a notch
    # to proper SA join() and select() syntax, and finally take it the final
    # step to an actual mapper.
    
    
    # Here we begin by creating the engine, which is a normal sqlite engine
    # storing it's data in memory (so there's no files left behind or
    # needed to clean up).  To use this, you must have the sqlite python
    # module installed, this is available at:
    #
    #  http://sourceforge.net/projects/pysqlite/
    #
    # If you want to see detailed logging for the internals of the SQLAlchemy
    # queries and logic, set echo=True, echo_uow=True, and uncomment the 
    # objectstore.LOG line below.
    
    engine = create_engine('sqlite', {'filename':':memory:'}, echo=False, echo_uow=False)
    # objectstore.LOG = True
    
    # Create the info table, which acts as the 'A' table in A-B-C, or as the 'User'
    # table if you're looking closely at the documentation.  This is a simple
    # table with one primary key, and a bit of arbitrary data associated with it.
    info_table = Table('infos', engine,
    	Column('pk', Integer, primary_key=True),
    	Column('info', String))
    
    # This is the 'C' table in the sequence, and has a many-to-many relationship
    # with 'info_table' through the 'B' table 'rel_table' we look at next.
    data_table = Table('data', engine,
    	Column('pk', Integer, primary_key=True),
    	Column('data_val', String))
    
    # The relationship table 'rel_table', in the position of 'B', holds the
    # relationships between the 'A' table 'info_table' and the 'C' table 
    # 'data_table' below.  A very simple table with two columns, the 'info_pk'
    # and the 'data_pk'.  It would be appropriate here to define each of these
    # columns as foreign keys for the appropriate tables.
    rel_table = Table('rels', engine,
    	Column('info_pk', Integer, ForeignKey(info_table.c.pk)),
    	Column('data_pk', Integer, ForeignKey(data_table.c.pk)))
    
    
    # Create each of the tables within the sqlite database
    info_table.create()
    rel_table.create()
    data_table.create()
    
    # Here's some simple insertion commands to populate the tables.
    info_table.insert().execute(
    	{'pk':1, 'info':'pk_1_info'},
    	{'pk':2, 'info':'pk_2_info'},
    	{'pk':3, 'info':'pk_3_info'},
    	{'pk':4, 'info':'pk_4_info'},
    	{'pk':5, 'info':'pk_5_info'})
    
    rel_table.insert().execute(
    	{'info_pk':1, 'data_pk':10},
    	{'info_pk':1, 'data_pk':11},
    	{'info_pk':1, 'data_pk':12},
    	{'info_pk':1, 'data_pk':13},
    	{'info_pk':2, 'data_pk':20},
    	{'info_pk':2, 'data_pk':21},
    	{'info_pk':2, 'data_pk':22},
    	{'info_pk':2, 'data_pk':23},
    	{'info_pk':3, 'data_pk':30},
    	{'info_pk':3, 'data_pk':31},
    	{'info_pk':3, 'data_pk':32},
    	{'info_pk':3, 'data_pk':33})
    
    data_table.insert().execute(
    	{'pk':10, 'data_val':'10_data'},
    	{'pk':11, 'data_val':'11_data'},
    	{'pk':12, 'data_val':'12_data'},
    	{'pk':13, 'data_val':'13_data'},
    	{'pk':20, 'data_val':'20_data'},
    	{'pk':21, 'data_val':'21_data'},
    	{'pk':22, 'data_val':'22_data'},
    	{'pk':23, 'data_val':'23_data'},
    	{'pk':30, 'data_val':'30_data'},
    	{'pk':31, 'data_val':'31_data'},
    	{'pk':32, 'data_val':'32_data'},
    	{'pk':33, 'data_val':'33_data'})
    # As you can see, we populated the table such that for each of the
    # first three primary keys in the table we have four entries in the
    # 'data_table', and the appropriate relations defined in the 'rel_table'
    
    # This is the raw SQL query we are trying to reproduce in SQLAlchemy
    sql_result = engine.text("""
       SELECT infos.pk, data.data_val
       FROM infos JOIN rels ON infos.pk = rels.info_pk
                  JOIN data ON rels.data_pk = data.pk;
             """).execute().fetchall()
    # Outputs:
    #[u'10_data'), (1, u'11_data'), (1, u'12_data'), (1, u'13_data'),
    # (2, u'20_data'), (2, u'21_data'), (2, u'22_data'), (2, u'23_data'),
    # (3, u'30_data'), (3, u'31_data'), (3, u'32_data'), (3, u'33_data')]((1,)
    print 'The result from the SQL Query:\n' + repr(sql_result)
    print
    
    # Here is the SA representation for the query above.  We first list the
    # columns we want in our result set:
    sas_result = select([data_table.c.data_val](info_table.c.pk,),
       # The next section contains the 'from_obj', which is the join rules we
       # specify to create the query.  In this case, we have two joins.
       # The first join is between the 'info_table' and 'rel_table':
       from_obj=[info_table.c.pk == rel_table.c.info_pk).join(
       # The second join is between the results of the first join (hence the
       # openended 'join(' on the line above) and the second half of the query,
       # binding the 'rel_table' with the 'data_table'.  We then close out the
       # query, execute, and fetch all the results.
        data_table, rel_table.c.data_pk == data_table.c.pk)](info_table.join(rel_table,)).execute().fetchall()
    
    # Outputs:
    #[u'10_data'), (1, u'11_data'), (1, u'12_data'), (1, u'13_data'),
    # (2, u'20_data'), (2, u'21_data'), (2, u'22_data'), (2, u'23_data'),
    # (3, u'30_data'), (3, u'31_data'), (3, u'32_data'), (3, u'33_data')]((1,)
    print 'The result from the SA SELECT Tokenized query:\n' + repr(sas_result)
    assert repr(sql_result) == repr(sas_result)
    print
    
    # Now we're going to look at doing this using mappers.  The first thing
    # necessary, of course, is to create the Object classes that will be mapped
    # to particular records in the respective tables.  You'll note that we do
    # not create a Object class for the 'rel_table'; this is because the
    # 'rel_table' exists only to create the relationship, and doesn't have any
    # meaning by itself.
    
    # Create the classes to integrate the mappers with:
    class Information(object):
    	pass
    
    class Data(object):
    	pass
    
    # Create the basic mappers, with no frills or modifications
    Information.mapper = mapper(Information, info_table)
    Data.mapper = mapper(Data, data_table)
    
    
    # Here we create the property for Information that builds the association
    # as above between the 'info_table' and the 'data_table'.  We use two joins
    # and an explicit secondary table to create the proper relation.
    
    Information.mapper.add_property('datas', relation(Data.mapper,
    	rel_table,     # This is the explicit secondary table used
    	primaryjoin=info_table.c.pk==rel_table.c.info_pk,
    	secondaryjoin=rel_table.c.data_pk==data_table.c.pk))
    
    # Now, to demonstrate, we pull all the available Information objects:
    for i in Information.mapper.select():
    	print "Examining: ", i.pk, i.info
    	# And, for each Information object, print out all the Data
    	# objects associated with it.
    	for d in i.datas:
    		print '\t', d.pk, d.data_val
    
    # Outputs:
    # Examining:  1 pk_1_info
    #         10 10_data
    #         11 11_data
    #         12 12_data
    #         13 13_data
    # Examining:  2 pk_2_info
    #         20 20_data
    #         21 21_data
    #         22 22_data
    #         23 23_data
    # Examining:  3 pk_3_info
    #         30 30_data
    #         31 31_data
    #         32 32_data
    #         33 33_data
    # Examining:  4 pk_4_info
    # Examining:  5 pk_5_info
