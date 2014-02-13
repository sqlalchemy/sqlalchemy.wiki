
    import sys
    from sqlalchemy import *
    
    # In this recipe we are building on a slight modification from the previous
    # recipes.  We have the same three tables, 'info' which acts as our primary
    # driving table, 'rels' acting as the glue that binds several tables together,
    # and 'data' which acts as the child table.
    
    # In this case, we're putting the 'rels' table to use specifying a range
    # of acceptable values to pull from the 'data' table.  A classic example
    # of this  (and, incidentally, my driving motivation) is a customer tour
    # tracker.  The customer is a repeat customer, and has a set of tours
    # identified by discrete intervals -- in this case, dates.  During each
    # tour, the customer does various things, and we want to get a list of
    # these things per each tour.
    #
    # In actual practice, most of the application is exactly the same as
    # the previous cases, the only difference being at a couple of the
    # queries.
    
    # As usual, set echo=True, echo_uow=True, and objectstore.LOG = True for
    # maximal verbosity
    engine = create_engine('sqlite', {'filename':':memory:'}, echo=False, echo_uow=False)
    # objectstore.LOG = True
    
    info_table = Table('infos', engine,
    	Column('pk', Integer, primary_key=True),
    	Column('info', String))
    
    data_table = Table('data', engine,
    	Column('data_pk', Integer, primary_key=True),
    	Column('info_pk', Integer, ForeignKey(info_table.c.pk)),
    	Column('timeval', Integer),
    	Column('data_val', String))
    
    # You'll notice above the 'timeval' column in the 'data' table.  This
    # corresponds to the 'start' and 'finish' columns before, which act
    # as the interval specifiers for our queries below.
    #
    # Each entry in the 'rels' table corresponds to a particular entry
    # in the 'infos' table, as does the 'data' entries, which makes
    # the 'infos' table the glue that keeps everything together.
    rel_table = Table('rels', engine,
    	Column('rel_pk', Integer, primary_key=True),
    	Column('info_pk', Integer, ForeignKey(info_table.c.pk)),
    	Column('start', Integer),
    	Column('finish', Integer))
    
    
    info_table.create()
    rel_table.create()
    data_table.create()
    
    info_table.insert().execute(
    	{'pk':1, 'info':'pk_1_info'},
    	{'pk':2, 'info':'pk_2_info'},
    	{'pk':3, 'info':'pk_3_info'},
    	{'pk':4, 'info':'pk_4_info'},
    	{'pk':5, 'info':'pk_5_info'})
    
    rel_table.insert().execute(
    	{'rel_pk':1, 'info_pk':1, 'start':10, 'finish':19},
    	{'rel_pk':2, 'info_pk':1, 'start':100, 'finish':199},
    	{'rel_pk':3, 'info_pk':2, 'start':20, 'finish':29},
    	{'rel_pk':4, 'info_pk':3, 'start':13, 'finish':23},
    	{'rel_pk':5, 'info_pk':5, 'start':15, 'finish':25})
    
    data_table.insert().execute(
    	{'data_pk':1, 'info_pk':1, 'timeval':11, 'data_val':'11_data'},
    	{'data_pk':2, 'info_pk':1, 'timeval':9, 'data_val':'9_data'},
    	{'data_pk':3, 'info_pk':1, 'timeval':13, 'data_val':'13_data'},
    	{'data_pk':4, 'info_pk':2, 'timeval':23, 'data_val':'23_data'},
    	{'data_pk':5, 'info_pk':2, 'timeval':13, 'data_val':'13_data'},
    	{'data_pk':6, 'info_pk':1, 'timeval':15, 'data_val':'15_data'})
    
    sql_result = engine.text("""
       SELECT infos.pk, data.data_val
       FROM infos JOIN rels ON infos.pk = rels.info_pk
                  JOIN data ON infos.pk = data.info_pk AND data.timeval >= rels.start AND data.timeval <= rels.finish;
             """).execute().fetchall()
    # Outputs:
    # [u'11_data'), (1, u'13_data'), (1, u'15_data'), (2, u'23_data')]((1,)
    print 'The result from the SQL Query:\n' + repr(sql_result)
    print
    
    sas_result = select([data_table.c.data_val](info_table.c.pk,),
       from_obj=[    data_table.c.timeval >= rel_table.c.start,
                 data_table.c.timeval <= rel_table.c.finish))](info_table.join(rel_table,
    	info_table.c.pk==rel_table.c.info_pk).join(data_table,
    	and_(rel_table.c.info_pk==data_table.c.info_pk,
    	)).execute().fetchall()
    
    # Outputs:
    # [u'30_data'), (3, u'31_data'), (3, u'32_data'), (3, u'33_data')]((3,)
    print 'The result from the SA SELECT Tokenized query:\n' + repr(sas_result)
    assert repr(sql_result) == repr(sas_result)
    print
    
    class Information(object):
    	pass
    
    class Relation(object):
    	pass
    
    class Data(object):
    	pass
    
    # Create the basic mappers, with no frills or modifications
    Information.mapper = mapper(Information, info_table)
    Data.mapper = mapper(Data, data_table)
    Relation.mapper = mapper(Relation, rel_table)
    
    # Here's the meat and bones of the example.  We create a
    # new property in the Relationship mapper that, in remarkably
    # poor nomenclature, is called 'datas'.  This property relates
    # to Data objects, and has an extensive primaryjoin that 
    # specifies, as above, the three rules necessary to pull the
    # correct data.
    #
    # Right at the end, you'll notice the 'foreignkey' requirement
    # added to explicitly tell SA which table is being used for
    # a foreignkey.  I'm of the personal opinion that this may
    # not be necessary, so check your documents and give it a
    # try yourself!
    Relation.mapper.add_property('datas', relation(Data.mapper,
    	primaryjoin=and_(Relation.c.info_pk==Data.c.info_pk,
    	Data.c.timeval >= Relation.c.start,
    	Data.c.timeval <= Relation.c.finish),
    	foreignkey=Data.c.info_pk))
    
    Information.mapper.add_property('rels', relation(Relation.mapper))
    
    info = Information.mapper.get(1)
    
    # A few checks to make sure the data is reasonably sane
    assert info
    assert len(info.rels) == 2
    assert len(info.rels[0](0).datas) == 3
    
    for i in Information.mapper.select():
    	print ("Information: ", i.pk)
    	for r in i.rels:
    		print ("Relation: ", r.start, r.finish)
    		for d in r.datas:
    			print(d.data_val)
    
    
    # Output:
    # ('Information: ', 1)
    # ('Relation: ', 10, 19)
    # 11_data
    # 13_data
    # 15_data
    # ('Relation: ', 100, 199)
    # ('Information: ', 2)
    # ('Relation: ', 20, 29)
    # 23_data
    # ('Information: ', 3)
    # ('Relation: ', 13, 23)
    # ('Information: ', 4)
    # ('Information: ', 5)
    # ('Relation: ', 15, 25)
    
