
from sa_gentestbase import *
MBase=Base
class AB( Test_AB0):
    def test_ABC_poly_1__inh_c__Ap_B__Alz_T__inhB_A__Bp_C__Blz_T__BAp_B__inhC_B__Cp___Clz_T__CAp_B__CBp_( me):
        meta=me.meta
        table_A = Table( 'A', meta,
            Column( 'linkA_id', Integer, ForeignKey( 'B.db_id', ), ),
            Column( 'name',   type= String, ),
            Column( 'db_id',   primary_key= True,   type= Integer, ),
        )
        table_B = Table( 'B', meta,
            Column( 'linkB_id', Integer, ForeignKey( 'C.db_id', ), ),
            Column( 'linkA_id', Integer, ForeignKey( 'B.db_id',     name= 'linkA_id_fk',     use_alter= True, ), ),
            Column( 'name',   type= String, ),
            Column( 'dataB',   type= String, ),
            Column( 'db_id',   primary_key= True,   type= Integer, ),
        )
        table_C = Table( 'C', meta,
            Column( 'name',   type= String, ),
            Column( 'dataC',   type= String, ),
            Column( 'dataB',   type= String, ),
            Column( 'linkA_id', Integer, ForeignKey( 'B.db_id',     name= 'linkA_id_fk',     use_alter= True, ), ),
            Column( 'linkC_id', Integer, ForeignKey( 'C.db_id',     name= 'linkC_id_fk',     use_alter= True, ), ),
            Column( 'linkB_id', Integer, ForeignKey( 'C.db_id',     name= 'linkB_id_fk',     use_alter= True, ), ),
            Column( 'db_id',   primary_key= True,   type= Integer, ),
        )

        meta.create_all()

        class A( MBase):
            props = ['db_id', 'linkA', 'name']
            data = property( lambda me: getattr( me, 'name', '<non?>'))
        class B( A):
            props = ['db_id', 'linkB', 'linkA', 'name', 'dataB']
            data = property( lambda me: getattr( me, 'dataB', '<non?>'))
        class C( B):
            props = ['db_id', 'name', 'dataC', 'dataB', 'linkA', 'linkC', 'linkB']
            data = property( lambda me: getattr( me, 'dataC', '<non?>'))

        pu_a = polymorphic_union( {
                        'A': table_A,
                        'C': table_C,
                        'B': table_B,
                        }, 'atype', 'pu_a', ) #concrete
        mapper_A = mapper( A, table_A,
                    polymorphic_identity= 'A',
                    polymorphic_on= pu_a.c.atype,
                    select_table= pu_a,
                    )
        mapper_A.add_property( 'linkA', relation( B,
                    foreignkey= table_A.c.linkA_id,
                    lazy= True,
                    primaryjoin= table_A.c.linkA_id == table_B.c.db_id,
                    remote_side= table_B.c.db_id,
                    uselist= False,
                    ) )

        pu_b = polymorphic_union( {
                        'C': table_C,
                        'B': table_B,
                        }, 'atype', 'pu_b', ) #concrete
        mapper_B = mapper( B, table_B,
                    concrete= True,
                    inherits= mapper_A,
                    polymorphic_identity= 'B',
                    polymorphic_on= pu_b.c.atype,
                    select_table= pu_b,
                    )
        mapper_B.add_property( 'linkA', relation( B,
                    foreignkey= table_B.c.linkA_id,
                    lazy= True,
                    post_update= True,
                    primaryjoin= table_B.c.linkA_id == table_B.c.db_id,
                    remote_side= table_B.c.db_id,
                    uselist= False,
                    ) )
        mapper_B.add_property( 'linkB', relation( C,
                    foreignkey= table_B.c.linkB_id,
                    lazy= True,
                    primaryjoin= table_B.c.linkB_id == table_C.c.db_id,
                    remote_side= table_C.c.db_id,
                    uselist= False,
                    ) )

        mapper_C = mapper( C, table_C,
                    concrete= True,
                    inherits= mapper_B,
                    polymorphic_identity= 'C',
                    )
        mapper_C.add_property( 'linkA', relation( B,
                    foreignkey= table_C.c.linkA_id,
                    lazy= True,
                    post_update= True,
                    primaryjoin= table_C.c.linkA_id == table_B.c.db_id,
                    remote_side= table_B.c.db_id,
                    uselist= False,
                    ) )
        mapper_C.add_property( 'linkC', relation( C,
                    foreignkey= table_C.c.linkC_id,
                    lazy= True,
                    post_update= True,
                    primaryjoin= table_C.c.linkC_id == table_C.c.db_id,
                    remote_side= table_C.c.db_id,
                    uselist= False,
                    ) )
        mapper_C.add_property( 'linkB', relation( C,
                    foreignkey= table_C.c.linkB_id,
                    lazy= True,
                    post_update= True,
                    primaryjoin= table_C.c.linkB_id == table_C.c.db_id,
                    remote_side= table_C.c.db_id,
                    uselist= False,
                    ) )




        #populate
        a = A()
        b = B()
        c = C()
        a.linkA = b
        a.name = 'anna'
        b.linkB = c
        b.linkA = b
        b.name = 'ben'
        b.dataB = 'gun'
        c.name = 'cc'
        c.dataC = 'mc'
        c.linkA = b

        session = create_session()
        session.save(a)
        session.save(b)
        session.save(c)
        session.flush()

        expects = [
            dict( klas= A, table= table_A, oid= a.db_id, exp_single= str(a),
                    exp_multi = [ str(a), str(b), str(c), ]),
            dict( klas= B, table= table_B, oid= b.db_id, exp_single= str(b),
                    exp_multi = [ str(b), str(c), ]),
            dict( klas= C, table= table_C, oid= c.db_id, exp_single= str(c),
                    exp_multi = [ str(c), ]),

        ]

        me.query( session, expects, idname='db_id' )

        """
    C.linkA->B;  B.linkB->C;  B.linkA->B;  A.linkA->B
FlushError: Circular dependency detected [
(   C( name=cc dataC=mc dataB=None linkA=>B/idNone/ben linkC=>C/idNone/cc1 linkB=None ),
    B( linkB=>C/idNone/cc linkA=>B/idNone/ben name=ben dataB=gun )
), (
    B( linkB=>C/idNone/cc linkA=>B/idNone/ben name=ben dataB=gun ),
    C( name=cc dataC=mc dataB=None linkA=>B/idNone/ben linkC=>C/idNone/cc1 linkB=None )
), (
    B( linkB=>C/idNone/cc linkA=>B/idNone/ben name=ben dataB=gun ),
    A( linkA=>B/idNone/ben name=anna )
)][]


"""










    def test_ABC_poly_1__inh_t__Ap_C1__Alz_T__inhB___Bp_A1__Blz_T__BAp___inhC_A__Cp_C1__Clz_T__CAp_C1__CBp_( me):
        meta=me.meta
        table_A = Table( 'A', meta,
            Column( 'linkA_id', Integer, ForeignKey( 'C.db_id',     name= 'linkA_id_fk',     use_alter= True, ), ),
            Column( 'name',   type= String, ),
            Column( 'db_id',   primary_key= True,   type= Integer, ),
        )
        table_B = Table( 'B', meta,
            Column( 'linkB_id', Integer, ForeignKey( 'A.db_id', ), ),
            Column( 'dataB',   type= String, ),
            Column( 'db_id',   primary_key= True,   type= Integer, ),
            Column( 'atype',   type= String, ),
        )
        table_C = Table( 'C', meta,
            Column( 'linkC_id', Integer, ForeignKey( 'C.db_id',     name= 'linkC_id_fk',     use_alter= True, ), ),
            Column( 'dataC',   type= String, ),
            Column( 'db_id', Integer, ForeignKey( 'B.db_id', ),   primary_key= True, ),
        )

        meta.create_all()

        class A( MBase):
            props = ['db_id', 'linkA', 'name']
            data = property( lambda me: getattr( me, 'name', '<non?>'))
        class B( MBase):
            props = ['db_id', 'linkB', 'dataB']
            data = property( lambda me: getattr( me, 'dataB', '<non?>'))
        class C( B):
            props = ['db_id', 'linkB', 'linkC', 'dataC', 'dataB']
            data = property( lambda me: getattr( me, 'dataC', '<non?>'))

        mapper_A = mapper( A, table_A,
                    polymorphic_identity= 'A',
                    )
        mapper_A.add_property( 'linkA', relation( C,
                    foreignkey= table_A.c.linkA_id,
                    lazy= False,
                    post_update= True,
                    primaryjoin= table_A.c.linkA_id == table_C.c.db_id,
                    remote_side= table_C.c.db_id,
                    uselist= False,
                    ) )

        pu_b = polymorphic_union( {
                        'C': join( table_B, table_C, table_C.c.db_id == table_B.c.db_id, ),
                        'B': table_B.select( table_B.c.atype == 'B', ).alias( 'bz4B' ),
                        }, None, 'pu_b', ) #tableinh
        mapper_B = mapper( B, table_B,
                    polymorphic_identity= 'B',
                    polymorphic_on= pu_b.c.atype,
                    select_table= pu_b,
                    )
        mapper_B.add_property( 'linkB', relation( A,
                    foreignkey= table_B.c.linkB_id,
                    lazy= False,
                    primaryjoin= table_B.c.linkB_id == table_A.c.db_id,
                    remote_side= table_A.c.db_id,
                    uselist= False,
                    ) )

        mapper_C = mapper( C, table_C,
                    inherit_condition= table_C.c.db_id == table_B.c.db_id,
                    inherits= mapper_B,
                    polymorphic_identity= 'C',
                    )
        mapper_C.add_property( 'linkC', relation( C,
                    foreignkey= table_C.c.linkC_id,
                    lazy= True,
                    post_update= True,
                    primaryjoin= table_C.c.linkC_id == table_C.c.db_id,
                    remote_side= table_C.c.db_id,
                    uselist= False,
                    ) )


        mapper_B1 = mapper( B, table_B.select( table_B.c.atype == 'B', ).alias( 'bz4B' ),
                    non_primary= True,
                    polymorphic_identity= 'B',
                    )



        #populate
        a = A()
        a1 = A()
        b = B()
        c = C()
        c1 = C()
        a.linkA = c1
        a.name = 'anna'
        a1.name = 'a1'
        b.linkB = a1
        b.dataB = 'gun'
        c.linkC = c1
        c.dataC = 'mc'
        c1.dataC = 'mc1'

        session = create_session()
        session.save(a)
        session.save(a1)
        session.save(b)
        session.save(c)
        session.save(c1)
        session.flush()

        expects = [
            dict( klas= A, table= table_A, oid= a.db_id, exp_single= str(a),
                    exp_multi = [ str(a), str(a1) ]),
            dict( klas= B, table= table_B, oid= b.db_id, exp_single= str(b),
                    exp_multi = [ str(b), str(c), str(c1) ]),
            dict( klas= C, table= table_C, oid= c.db_id, exp_single= str(c),
                    exp_multi = [ str(c), str(c1) ]),

        ]

        me.query( session, expects, idname='db_id' )

        """
A.query_BASE_instances: AssertionError: exp=['A( linkA=>C/id1/cc1 name=anna )', 'A( linkA=None name=a1 )'], res=['A( linkA=>C/id1/<non> name=anna )', 'A( linkA=None name=a1 )']
A.query_ALL_instances: AssertionError: exp=['A( linkA=>C/id1/cc1 name=anna )', 'A( linkA=None name=a1 )'], res=['A( linkA=>C/id1/<non> name=anna )', 'A( linkA=None name=a1 )']
B.query_ALL_instances: AssertionError: exp=['B( linkB=>A/id1/a1 dataB=gun )', 'C( linkB=None linkC=>C/id1/cc1 dataC=mc dataB=None )', 'C( linkB=None linkC=None dataC=mc1 dataB=None )'], res=['B( linkB=>A/id1/a1 dataB=gun )', 'C( linkB=None linkC=None dataC=mc dataB=None )', 'C( linkB=None linkC=None dataC=mc1 dataB=None )']
B.query_SUB_instances: AssertionError: exp=['C( linkB=None linkC=>C/id1/cc1 dataC=mc dataB=None )', 'C( linkB=None linkC=None dataC=mc1 dataB=None )'], res=['C( linkB=None linkC=None dataC=mc dataB=None )', 'C( linkB=None linkC=None dataC=mc1 dataB=None )']
C.query_BASE_instances: AssertionError: exp=['C( linkB=None linkC=>C/id1/cc1 dataC=mc dataB=None )', 'C( linkB=None linkC=None dataC=mc1 dataB=None )'], res=['C( linkB=None linkC=None dataC=mc dataB=None )', 'C( linkB=None linkC=None dataC=mc1 dataB=None )']
C.query_ALL_instances: AssertionError: exp=['C( linkB=None linkC=>C/id1/cc1 dataC=mc dataB=None )', 'C( linkB=None linkC=None dataC=mc1 dataB=None )'], res=['C( linkB=None linkC=None dataC=mc dataB=None )', 'C( linkB=None linkC=None dataC=mc1 dataB=None )']


"""
    def test_ABC_poly_1__inh_t__Ap_C1__Alz_T__inhB___Bp_A1__Blz_F__BAp___inhC_A__Cp_C1__Clz_T__CAp___CBp_( me):
        meta=me.meta
        table_A = Table( 'A', meta,
            Column( 'linkA_id', Integer, ForeignKey( 'C.db_id',     name= 'linkA_id_fk',     use_alter= True, ), ),
            Column( 'name',   type= String, ),
            Column( 'db_id',   primary_key= True,   type= Integer, ),
        )
        table_B = Table( 'B', meta,
            Column( 'linkB_id', Integer, ForeignKey( 'A.db_id', ), ),
            Column( 'dataB',   type= String, ),
            Column( 'db_id',   primary_key= True,   type= Integer, ),
            Column( 'atype',   type= String, ),
        )
        table_C = Table( 'C', meta,
            Column( 'linkC_id', Integer, ForeignKey( 'C.db_id',     name= 'linkC_id_fk',     use_alter= True, ), ),
            Column( 'dataC',   type= String, ),
            Column( 'db_id', Integer, ForeignKey( 'B.db_id', ),   primary_key= True, ),
        )

        meta.create_all()

        class A( MBase):
            props = ['db_id', 'linkA', 'name']
            data = property( lambda me: getattr( me, 'name', '<non?>'))
        class B( MBase):
            props = ['db_id', 'linkB', 'dataB']
            data = property( lambda me: getattr( me, 'dataB', '<non?>'))
        class C( B):
            props = ['db_id', 'linkB', 'linkC', 'dataC', 'dataB']
            data = property( lambda me: getattr( me, 'dataC', '<non?>'))

        mapper_A = mapper( A, table_A,
                    polymorphic_identity= 'A',
                    )
        mapper_A.add_property( 'linkA', relation( C,
                    foreignkey= table_A.c.linkA_id,
                    lazy= False,
                    post_update= True,
                    primaryjoin= table_A.c.linkA_id == table_C.c.db_id,
                    remote_side= table_C.c.db_id,
                    uselist= False,
                    ) )

        pu_b = polymorphic_union( {
                        'C': join( table_B, table_C, table_C.c.db_id == table_B.c.db_id, ),
                        'B': table_B.select( table_B.c.atype == 'B', ).alias( 'bz4B' ),
                        }, None, 'pu_b', ) #tableinh
        mapper_B = mapper( B, table_B,
                    polymorphic_identity= 'B',
                    polymorphic_on= pu_b.c.atype,
                    select_table= pu_b,
                    )
        mapper_B.add_property( 'linkB', relation( A,
                    foreignkey= table_B.c.linkB_id,
                    lazy= False,
                    primaryjoin= table_B.c.linkB_id == table_A.c.db_id,
                    remote_side= table_A.c.db_id,
                    uselist= False,
                    ) )

        mapper_C = mapper( C, table_C,
                    inherit_condition= table_C.c.db_id == table_B.c.db_id,
                    inherits= mapper_B,
                    polymorphic_identity= 'C',
                    )
        mapper_C.add_property( 'linkC', relation( C,
                    foreignkey= table_C.c.linkC_id,
                    lazy= True,
                    post_update= True,
                    primaryjoin= table_C.c.linkC_id == table_C.c.db_id,
                    remote_side= table_C.c.db_id,
                    uselist= False,
                    ) )


        mapper_B1 = mapper( B, table_B.select( table_B.c.atype == 'B', ).alias( 'bz4B' ),
                    non_primary= True,
                    polymorphic_identity= 'B',
                    )



        #populate
        a = A()
        a1 = A()
        b = B()
        c = C()
        c1 = C()
        a.linkA = c1
        a.name = 'anna'
        a1.name = 'a1'
        b.linkB = a1
        b.dataB = 'gun'
        c.linkC = c1
        c.dataC = 'mc'
        c1.dataC = 'mc1'

        session = create_session()
        session.save(a)
        session.save(a1)
        session.save(b)
        session.save(c)
        session.save(c1)
        session.flush()

        expects = [
            dict( klas= A, table= table_A, oid= a.db_id, exp_single= str(a),
                    exp_multi = [ str(a), str(a1) ]),
            dict( klas= B, table= table_B, oid= b.db_id, exp_single= str(b),
                    exp_multi = [ str(b), str(c), str(c1) ]),
            dict( klas= C, table= table_C, oid= c.db_id, exp_single= str(c),
                    exp_multi = [ str(c), str(c1) ]),

        ]

        me.query( session, expects, idname='db_id' )

        """
A.query_BASE_instances: AssertionError: exp=['A( linkA=>C/id1/cc1 name=anna )', 'A( linkA=None name=a1 )'], res=['A( linkA=>C/id1/<non> name=anna )', 'A( linkA=None name=a1 )']
A.query_ALL_instances: AssertionError: exp=['A( linkA=>C/id1/cc1 name=anna )', 'A( linkA=None name=a1 )'], res=['A( linkA=>C/id1/<non> name=anna )', 'A( linkA=None name=a1 )']
B.query_ALL_instances: AssertionError: exp=['B( linkB=>A/id1/a1 dataB=gun )', 'C( linkB=None linkC=>C/id1/cc1 dataC=mc dataB=None )', 'C( linkB=None linkC=None dataC=mc1 dataB=None )'], res=['B( linkB=>A/id1/a1 dataB=gun )', 'C( linkB=None linkC=None dataC=mc dataB=None )', 'C( linkB=None linkC=None dataC=mc1 dataB=None )']
B.query_SUB_instances: AssertionError: exp=['C( linkB=None linkC=>C/id1/cc1 dataC=mc dataB=None )', 'C( linkB=None linkC=None dataC=mc1 dataB=None )'], res=['C( linkB=None linkC=None dataC=mc dataB=None )', 'C( linkB=None linkC=None dataC=mc1 dataB=None )']
C.query_BASE_instances: AssertionError: exp=['C( linkB=None linkC=>C/id1/cc1 dataC=mc dataB=None )', 'C( linkB=None linkC=None dataC=mc1 dataB=None )'], res=['C( linkB=None linkC=None dataC=mc dataB=None )', 'C( linkB=None linkC=None dataC=mc1 dataB=None )']
C.query_ALL_instances: AssertionError: exp=['C( linkB=None linkC=>C/id1/cc1 dataC=mc dataB=None )', 'C( linkB=None linkC=None dataC=mc1 dataB=None )'], res=['C( linkB=None linkC=None dataC=mc dataB=None )', 'C( linkB=None linkC=None dataC=mc1 dataB=None )']


"""





    def test_ABC_poly_1__inh_c__Ap_A1__Alz_T__inhB_A__Bp_B1__Blz_T__BAp_A1__inhC_A__Cp_C1__Clz_T__CAp___CBp_( me):
        meta=me.meta
        table_A = Table( 'A', meta,
            Column( 'linkA_id', Integer, ForeignKey( 'A.db_id',     name= 'linkA_id_fk',     use_alter= True, ), ),
            Column( 'name',   type= String, ),
            Column( 'db_id',   primary_key= True,   type= Integer, ),
        )
        table_B = Table( 'B', meta,
            Column( 'linkB_id', Integer, ForeignKey( 'B.db_id',     name= 'linkB_id_fk',     use_alter= True, ), ),
            Column( 'linkA_id', Integer, ForeignKey( 'A.db_id', ), ),
            Column( 'name',   type= String, ),
            Column( 'dataB',   type= String, ),
            Column( 'db_id',   primary_key= True,   type= Integer, ),
        )
        table_C = Table( 'C', meta,
            Column( 'name',   type= String, ),
            Column( 'dataC',   type= String, ),
            Column( 'dataB',   type= String, ),
            Column( 'linkA_id', Integer, ForeignKey( 'A.db_id', ), ),
            Column( 'linkC_id', Integer, ForeignKey( 'C.db_id',     name= 'linkC_id_fk',     use_alter= True, ), ),
            Column( 'linkB_id', Integer, ForeignKey( 'B.db_id', ), ),
            Column( 'db_id',   primary_key= True,   type= Integer, ),
        )

        meta.create_all()

        class A( MBase):
            props = ['db_id', 'linkA', 'name']
            data = property( lambda me: getattr( me, 'name', '<non?>'))
        class B( A):
            props = ['db_id', 'linkB', 'linkA', 'name', 'dataB']
            data = property( lambda me: getattr( me, 'dataB', '<non?>'))
        class C( B):
            props = ['db_id', 'name', 'dataC', 'dataB', 'linkA', 'linkC', 'linkB']
            data = property( lambda me: getattr( me, 'dataC', '<non?>'))

        pu_a = polymorphic_union( {
                        'A': table_A,
                        'C': table_C,
                        'B': table_B,
                        }, 'atype', 'pu_a', ) #concrete
        mapper_A = mapper( A, table_A,
                    polymorphic_identity= 'A',
                    polymorphic_on= pu_a.c.atype,
                    select_table= pu_a,
                    )
        mapper_A.add_property( 'linkA', relation( A,
                    foreignkey= table_A.c.linkA_id,
                    lazy= True,
                    post_update= True,
                    primaryjoin= table_A.c.linkA_id == table_A.c.db_id,
                    remote_side= table_A.c.db_id,
                    uselist= False,
                    ) )

        pu_b = polymorphic_union( {
                        'C': table_C,
                        'B': table_B,
                        }, 'atype', 'pu_b', ) #concrete
        mapper_B = mapper( B, table_B,
                    concrete= True,
                    inherits= mapper_A,
                    polymorphic_identity= 'B',
                    polymorphic_on= pu_b.c.atype,
                    select_table= pu_b,
                    )
        mapper_B.add_property( 'linkA', relation( A,
                    foreignkey= table_B.c.linkA_id,
                    lazy= True,
                    primaryjoin= table_B.c.linkA_id == table_A.c.db_id,
                    remote_side= table_A.c.db_id,
                    uselist= False,
                    ) )
        mapper_B.add_property( 'linkB', relation( B,
                    foreignkey= table_B.c.linkB_id,
                    lazy= True,
                    post_update= True,
                    primaryjoin= table_B.c.linkB_id == table_B.c.db_id,
                    remote_side= table_B.c.db_id,
                    uselist= False,
                    ) )

        mapper_C = mapper( C, table_C,
                    concrete= True,
                    inherits= mapper_B,
                    polymorphic_identity= 'C',
                    )
        mapper_C.add_property( 'linkA', relation( A,
                    foreignkey= table_C.c.linkA_id,
                    lazy= True,
                    primaryjoin= table_C.c.linkA_id == table_A.c.db_id,
                    remote_side= table_A.c.db_id,
                    uselist= False,
                    ) )
        mapper_C.add_property( 'linkC', relation( C,
                    foreignkey= table_C.c.linkC_id,
                    lazy= True,
                    post_update= True,
                    primaryjoin= table_C.c.linkC_id == table_C.c.db_id,
                    remote_side= table_C.c.db_id,
                    uselist= False,
                    ) )
        mapper_C.add_property( 'linkB', relation( B,
                    foreignkey= table_C.c.linkB_id,
                    lazy= True,
                    primaryjoin= table_C.c.linkB_id == table_B.c.db_id,
                    remote_side= table_B.c.db_id,
                    uselist= False,
                    ) )




        #populate
        a = A()
        a1 = A()
        b = B()
        b1 = B()
        c = C()
        c1 = C()
        a.linkA = a1
        a.name = 'anna'
        a1.name = 'a1'
        b.linkB = b1
        b.linkA = a1
        b.name = 'ben'
        b.dataB = 'gun'
        b1.name = 'bb1'
        b1.dataB = 'b1'
        c.name = 'cc'
        c.dataC = 'mc'
        c.linkC = c1
        c1.name = 'cc1'
        c1.dataC = 'mc1'

        session = create_session()
        session.save(a)
        session.save(a1)
        session.save(b)
        session.save(b1)
        session.save(c)
        session.save(c1)
        session.flush()

        expects = [
            dict( klas= A, table= table_A, oid= a.db_id, exp_single= str(a),
                    exp_multi = [ str(a), str(a1), str(b), str(b1), str(c), str(c1) ]),
            dict( klas= B, table= table_B, oid= b.db_id, exp_single= str(b),
                    exp_multi = [ str(b), str(b1), str(c), str(c1) ]),
            dict( klas= C, table= table_C, oid= c.db_id, exp_single= str(c),
                    exp_multi = [ str(c), str(c1) ]),

        ]

        me.query( session, expects, idname='db_id' )

        """
A.query_ALL_instances: AssertionError: exp=['A( linkA=>A/id1/a1 name=anna )', 'A( linkA=None name=a1 )', 'B( linkB=>B/id1/bb1 linkA=>A/id1/a1 name=ben dataB=gun )', 'B( linkB=None linkA=None name=bb1 dataB=b1 )', 'C( name=cc dataC=mc dataB=None linkA=None linkC=>C/id1/cc1 linkB=None )', 'C( name=cc1 dataC=mc1 dataB=None linkA=None linkC=None linkB=None )'], res=['A( linkA=>A/id1/a1 name=anna )', 'A( linkA=None name=a1 )', 'B( linkB=>C/id1/cc1 linkA=>A/id1/a1 name=ben dataB=gun )', 'B( linkB=None linkA=None name=bb1 dataB=b1 )', 'C( name=cc dataC=mc dataB=None linkA=None linkC=>C/id1/cc1 linkB=None )', 'C( name=cc1 dataC=mc1 dataB=None linkA=None linkC=None linkB=None )']
A.query_SUB_instances: AssertionError: exp=['B( linkB=>B/id1/bb1 linkA=>A/id1/a1 name=ben dataB=gun )', 'B( linkB=None linkA=None name=bb1 dataB=b1 )', 'C( name=cc dataC=mc dataB=None linkA=None linkC=>C/id1/cc1 linkB=None )', 'C( name=cc1 dataC=mc1 dataB=None linkA=None linkC=None linkB=None )'], res=['B( linkB=>C/id1/cc1 linkA=>A/id1/a1 name=ben dataB=gun )', 'B( linkB=None linkA=None name=bb1 dataB=b1 )', 'C( name=cc dataC=mc dataB=None linkA=None linkC=>C/id1/cc1 linkB=None )', 'C( name=cc1 dataC=mc1 dataB=None linkA=None linkC=None linkB=None )']
B.query_BASE_instances: AssertionError: exp=['B( linkB=>B/id1/bb1 linkA=>A/id1/a1 name=ben dataB=gun )', 'B( linkB=None linkA=None name=bb1 dataB=b1 )'], res=['B( linkB=>C/id1/cc1 linkA=>A/id1/a1 name=ben dataB=gun )', 'B( linkB=None linkA=None name=bb1 dataB=b1 )']
B.query_ALL_instances: AssertionError: exp=['B( linkB=>B/id1/bb1 linkA=>A/id1/a1 name=ben dataB=gun )', 'B( linkB=None linkA=None name=bb1 dataB=b1 )', 'C( name=cc dataC=mc dataB=None linkA=None linkC=>C/id1/cc1 linkB=None )', 'C( name=cc1 dataC=mc1 dataB=None linkA=None linkC=None linkB=None )'], res=['B( linkB=>C/id1/cc1 linkA=>A/id1/a1 name=ben dataB=gun )', 'B( linkB=None linkA=None name=bb1 dataB=b1 )', 'C( name=cc dataC=mc dataB=None linkA=None linkC=>C/id1/cc1 linkB=None )', 'C( name=cc1 dataC=mc1 dataB=None linkA=None linkC=None linkB=None )']


"""

    def test_ABC_poly_1__inh_c__Ap_B1__Alz_T__inhB_A__Bp_C__Blz_T__BAp___inhC_B__Cp_C1__Clz_T__CAp___CBp_( me):
        meta=me.meta
        table_A = Table( 'A', meta,
            Column( 'linkA_id', Integer, ForeignKey( 'B.db_id', ), ),
            Column( 'name',   type= String, ),
            Column( 'db_id',   primary_key= True,   type= Integer, ),
        )
        table_B = Table( 'B', meta,
            Column( 'linkB_id', Integer, ForeignKey( 'C.db_id', ), ),
            Column( 'linkA_id', Integer, ForeignKey( 'B.db_id',     name= 'linkA_id_fk',     use_alter= True, ), ),
            Column( 'name',   type= String, ),
            Column( 'dataB',   type= String, ),
            Column( 'db_id',   primary_key= True,   type= Integer, ),
        )
        table_C = Table( 'C', meta,
            Column( 'name',   type= String, ),
            Column( 'dataC',   type= String, ),
            Column( 'dataB',   type= String, ),
            Column( 'linkA_id', Integer, ForeignKey( 'B.db_id',     name= 'linkA_id_fk',     use_alter= True, ), ),
            Column( 'linkC_id', Integer, ForeignKey( 'C.db_id',     name= 'linkC_id_fk',     use_alter= True, ), ),
            Column( 'linkB_id', Integer, ForeignKey( 'C.db_id',     name= 'linkB_id_fk',     use_alter= True, ), ),
            Column( 'db_id',   primary_key= True,   type= Integer, ),
        )

        meta.create_all()

        class A( MBase):
            props = ['db_id', 'linkA', 'name']
            data = property( lambda me: getattr( me, 'name', '<non?>'))
        class B( A):
            props = ['db_id', 'linkB', 'linkA', 'name', 'dataB']
            data = property( lambda me: getattr( me, 'dataB', '<non?>'))
        class C( B):
            props = ['db_id', 'name', 'dataC', 'dataB', 'linkA', 'linkC', 'linkB']
            data = property( lambda me: getattr( me, 'dataC', '<non?>'))

        pu_a = polymorphic_union( {
                        'A': table_A,
                        'C': table_C,
                        'B': table_B,
                        }, 'atype', 'pu_a', ) #concrete
        mapper_A = mapper( A, table_A,
                    polymorphic_identity= 'A',
                    polymorphic_on= pu_a.c.atype,
                    select_table= pu_a,
                    )
        mapper_A.add_property( 'linkA', relation( B,
                    foreignkey= table_A.c.linkA_id,
                    lazy= True,
                    primaryjoin= table_A.c.linkA_id == table_B.c.db_id,
                    remote_side= table_B.c.db_id,
                    uselist= False,
                    ) )

        pu_b = polymorphic_union( {
                        'C': table_C,
                        'B': table_B,
                        }, 'atype', 'pu_b', ) #concrete
        mapper_B = mapper( B, table_B,
                    concrete= True,
                    inherits= mapper_A,
                    polymorphic_identity= 'B',
                    polymorphic_on= pu_b.c.atype,
                    select_table= pu_b,
                    )
        mapper_B.add_property( 'linkA', relation( B,
                    foreignkey= table_B.c.linkA_id,
                    lazy= True,
                    post_update= True,
                    primaryjoin= table_B.c.linkA_id == table_B.c.db_id,
                    remote_side= table_B.c.db_id,
                    uselist= False,
                    ) )
        mapper_B.add_property( 'linkB', relation( C,
                    foreignkey= table_B.c.linkB_id,
                    lazy= True,
                    primaryjoin= table_B.c.linkB_id == table_C.c.db_id,
                    remote_side= table_C.c.db_id,
                    uselist= False,
                    ) )

        mapper_C = mapper( C, table_C,
                    concrete= True,
                    inherits= mapper_B,
                    polymorphic_identity= 'C',
                    )
        mapper_C.add_property( 'linkA', relation( B,
                    foreignkey= table_C.c.linkA_id,
                    lazy= True,
                    post_update= True,
                    primaryjoin= table_C.c.linkA_id == table_B.c.db_id,
                    remote_side= table_B.c.db_id,
                    uselist= False,
                    ) )
        mapper_C.add_property( 'linkC', relation( C,
                    foreignkey= table_C.c.linkC_id,
                    lazy= True,
                    post_update= True,
                    primaryjoin= table_C.c.linkC_id == table_C.c.db_id,
                    remote_side= table_C.c.db_id,
                    uselist= False,
                    ) )
        mapper_C.add_property( 'linkB', relation( C,
                    foreignkey= table_C.c.linkB_id,
                    lazy= True,
                    post_update= True,
                    primaryjoin= table_C.c.linkB_id == table_C.c.db_id,
                    remote_side= table_C.c.db_id,
                    uselist= False,
                    ) )




        #populate
        a = A()
        b = B()
        b1 = B()
        c = C()
        c1 = C()
        a.linkA = b1
        a.name = 'anna'
        b.linkB = c
        b.name = 'ben'
        b.dataB = 'gun'
        b1.name = 'bb1'
        b1.dataB = 'b1'
        c.name = 'cc'
        c.dataC = 'mc'
        c.linkC = c1
        c1.name = 'cc1'
        c1.dataC = 'mc1'

        session = create_session()
        session.save(a)
        session.save(b)
        session.save(b1)
        session.save(c)
        session.save(c1)
        session.flush()

        expects = [
            dict( klas= A, table= table_A, oid= a.db_id, exp_single= str(a),
                    exp_multi = [ str(a), str(b), str(b1), str(c), str(c1) ]),
            dict( klas= B, table= table_B, oid= b.db_id, exp_single= str(b),
                    exp_multi = [ str(b), str(b1), str(c), str(c1) ]),
            dict( klas= C, table= table_C, oid= c.db_id, exp_single= str(c),
                    exp_multi = [ str(c), str(c1) ]),

        ]

        me.query( session, expects, idname='db_id' )

        """
A.query_BASE_instances: AssertionError: exp=['A( linkA=>B/id1/bb1 name=anna )'], res=['A( linkA=>C/id1/cc name=anna )']
A.query_ALL_instances: AssertionError: exp=['A( linkA=>B/id1/bb1 name=anna )', 'B( linkB=>C/id1/cc linkA=None name=ben dataB=gun )', 'B( linkB=None linkA=None name=bb1 dataB=b1 )', 'C( name=cc dataC=mc dataB=None linkA=None linkC=>C/id2/cc1 linkB=None )', 'C( name=cc1 dataC=mc1 dataB=None linkA=None linkC=None linkB=None )'], res=['A( linkA=>C/id1/cc name=anna )', 'B( linkB=>C/id1/cc linkA=None name=ben dataB=gun )', 'B( linkB=None linkA=None name=bb1 dataB=b1 )', 'C( name=cc dataC=mc dataB=None linkA=None linkC=>C/id2/cc1 linkB=None )', 'C( name=cc1 dataC=mc1 dataB=None linkA=None linkC=None linkB=None )']


"""





    def test_ABC_poly_1__inh_c__Ap_A1__Alz_T__inhB_A__Bp_B__Blz_T__BAp_A1__inhC_A__Cp___Clz_T__CAp___CBp_( me):
        meta=me.meta
        table_A = Table( 'A', meta,
            Column( 'linkA_id', Integer, ForeignKey( 'A.db_id',     name= 'linkA_id_fk',     use_alter= True, ), ),
            Column( 'name',   type= String, ),
            Column( 'db_id',   primary_key= True,   type= Integer, ),
        )
        table_B = Table( 'B', meta,
            Column( 'linkB_id', Integer, ForeignKey( 'B.db_id',     name= 'linkB_id_fk',     use_alter= True, ), ),
            Column( 'linkA_id', Integer, ForeignKey( 'A.db_id', ), ),
            Column( 'name',   type= String, ),
            Column( 'dataB',   type= String, ),
            Column( 'db_id',   primary_key= True,   type= Integer, ),
        )
        table_C = Table( 'C', meta,
            Column( 'linkB_id', Integer, ForeignKey( 'B.db_id', ), ),
            Column( 'linkA_id', Integer, ForeignKey( 'A.db_id', ), ),
            Column( 'name',   type= String, ),
            Column( 'dataC',   type= String, ),
            Column( 'dataB',   type= String, ),
            Column( 'db_id',   primary_key= True,   type= Integer, ),
        )

        meta.create_all()

        class A( MBase):
            props = ['db_id', 'linkA', 'name']
            data = property( lambda me: getattr( me, 'name', '<non?>'))
        class B( A):
            props = ['db_id', 'linkB', 'linkA', 'name', 'dataB']
            data = property( lambda me: getattr( me, 'dataB', '<non?>'))
        class C( B):
            props = ['db_id', 'linkB', 'linkA', 'name', 'dataC', 'dataB']
            data = property( lambda me: getattr( me, 'dataC', '<non?>'))

        pu_a = polymorphic_union( {
                        'A': table_A,
                        'C': table_C,
                        'B': table_B,
                        }, 'atype', 'pu_a', ) #concrete
        mapper_A = mapper( A, table_A,
                    polymorphic_identity= 'A',
                    polymorphic_on= pu_a.c.atype,
                    select_table= pu_a,
                    )
        mapper_A.add_property( 'linkA', relation( A,
                    foreignkey= table_A.c.linkA_id,
                    lazy= True,
                    post_update= True,
                    primaryjoin= table_A.c.linkA_id == table_A.c.db_id,
                    remote_side= table_A.c.db_id,
                    uselist= False,
                    ) )

        pu_b = polymorphic_union( {
                        'C': table_C,
                        'B': table_B,
                        }, 'atype', 'pu_b', ) #concrete
        mapper_B = mapper( B, table_B,
                    concrete= True,
                    inherits= mapper_A,
                    polymorphic_identity= 'B',
                    polymorphic_on= pu_b.c.atype,
                    select_table= pu_b,
                    )
        mapper_B.add_property( 'linkA', relation( A,
                    foreignkey= table_B.c.linkA_id,
                    lazy= True,
                    primaryjoin= table_B.c.linkA_id == table_A.c.db_id,
                    remote_side= table_A.c.db_id,
                    uselist= False,
                    ) )
        mapper_B.add_property( 'linkB', relation( B,
                    foreignkey= table_B.c.linkB_id,
                    lazy= True,
                    post_update= True,
                    primaryjoin= table_B.c.linkB_id == table_B.c.db_id,
                    remote_side= table_B.c.db_id,
                    uselist= False,
                    ) )

        mapper_C = mapper( C, table_C,
                    concrete= True,
                    inherits= mapper_B,
                    polymorphic_identity= 'C',
                    )
        mapper_C.add_property( 'linkA', relation( A,
                    foreignkey= table_C.c.linkA_id,
                    lazy= True,
                    primaryjoin= table_C.c.linkA_id == table_A.c.db_id,
                    remote_side= table_A.c.db_id,
                    uselist= False,
                    ) )
        mapper_C.add_property( 'linkB', relation( B,
                    foreignkey= table_C.c.linkB_id,
                    lazy= True,
                    primaryjoin= table_C.c.linkB_id == table_B.c.db_id,
                    remote_side= table_B.c.db_id,
                    uselist= False,
                    ) )




        #populate
        a = A()
        a1 = A()
        b = B()
        c = C()
        a.linkA = a1
        a.name = 'anna'
        a1.name = 'a1'
        b.linkB = b
        b.linkA = a1
        b.name = 'ben'
        b.dataB = 'gun'
        c.name = 'cc'
        c.dataC = 'mc'

        session = create_session()
        session.save(a)
        session.save(a1)
        session.save(b)
        session.save(c)
        session.flush()

        expects = [
            dict( klas= A, table= table_A, oid= a.db_id, exp_single= str(a),
                    exp_multi = [ str(a), str(a1), str(b), str(c) ]),
            dict( klas= B, table= table_B, oid= b.db_id, exp_single= str(b),
                    exp_multi = [ str(b), str(c) ]),
            dict( klas= C, table= table_C, oid= c.db_id, exp_single= str(c),
                    exp_multi = [ str(c) ]),

        ]

        me.query( session, expects, idname='db_id' )

        """
A.query_ALL_instances: AssertionError: exp=['A( linkA=>A/id2/a1 name=anna )', 'A( linkA=None name=a1 )', 'B( linkB=>B/id1/ben linkA=>A/id2/a1 name=ben dataB=gun )', 'C( linkB=None linkA=None name=cc dataC=mc dataB=None )'], res=['A( linkA=>A/id2/a1 name=anna )', 'A( linkA=None name=a1 )', 'B( linkB=>C/id1/cc linkA=>A/id2/a1 name=ben dataB=gun )', 'C( linkB=None linkA=None name=cc dataC=mc dataB=None )']
A.query_SUB_instances: AssertionError: exp=['B( linkB=>B/id1/ben linkA=>A/id2/a1 name=ben dataB=gun )', 'C( linkB=None linkA=None name=cc dataC=mc dataB=None )'], res=['B( linkB=>C/id1/cc linkA=>A/id2/a1 name=ben dataB=gun )', 'C( linkB=None linkA=None name=cc dataC=mc dataB=None )']
B.query_BASE_instances: AssertionError: exp=['B( linkB=>B/id1/ben linkA=>A/id2/a1 name=ben dataB=gun )'], res=['B( linkB=>C/id1/cc linkA=>A/id2/a1 name=ben dataB=gun )']
B.query_ALL_instances: AssertionError: exp=['B( linkB=>B/id1/ben linkA=>A/id2/a1 name=ben dataB=gun )', 'C( linkB=None linkA=None name=cc dataC=mc dataB=None )'], res=['B( linkB=>C/id1/cc linkA=>A/id2/a1 name=ben dataB=gun )', 'C( linkB=None linkA=None name=cc dataC=mc dataB=None )']


"""



    def test_ABC_poly_1__inh_c__Ap_A__Alz_T__inhB_A__Bp_B1__Blz_T__BAp_A__inhC_B__Cp___Clz_T__CAp___CBp_( me):
        meta=me.meta
        table_A = Table( 'A', meta,
            Column( 'linkA_id', Integer, ForeignKey( 'A.db_id',     name= 'linkA_id_fk',     use_alter= True, ), ),
            Column( 'name',   type= String, ),
            Column( 'db_id',   primary_key= True,   type= Integer, ),
        )
        table_B = Table( 'B', meta,
            Column( 'linkB_id', Integer, ForeignKey( 'B.db_id',     name= 'linkB_id_fk',     use_alter= True, ), ),
            Column( 'linkA_id', Integer, ForeignKey( 'A.db_id', ), ),
            Column( 'name',   type= String, ),
            Column( 'dataB',   type= String, ),
            Column( 'db_id',   primary_key= True,   type= Integer, ),
        )
        table_C = Table( 'C', meta,
            Column( 'linkB_id', Integer, ForeignKey( 'B.db_id', ), ),
            Column( 'linkA_id', Integer, ForeignKey( 'A.db_id', ), ),
            Column( 'name',   type= String, ),
            Column( 'dataC',   type= String, ),
            Column( 'dataB',   type= String, ),
            Column( 'db_id',   primary_key= True,   type= Integer, ),
        )

        meta.create_all()

        class A( MBase):
            props = ['db_id', 'linkA', 'name']
            data = property( lambda me: getattr( me, 'name', '<non?>'))
        class B( A):
            props = ['db_id', 'linkB', 'linkA', 'name', 'dataB']
            data = property( lambda me: getattr( me, 'dataB', '<non?>'))
        class C( B):
            props = ['db_id', 'linkB', 'linkA', 'name', 'dataC', 'dataB']
            data = property( lambda me: getattr( me, 'dataC', '<non?>'))

        pu_a = polymorphic_union( {
                        'A': table_A,
                        'C': table_C,
                        'B': table_B,
                        }, 'atype', 'pu_a', ) #concrete
        mapper_A = mapper( A, table_A,
                    polymorphic_identity= 'A',
                    polymorphic_on= pu_a.c.atype,
                    select_table= pu_a,
                    )
        mapper_A.add_property( 'linkA', relation( A,
                    foreignkey= table_A.c.linkA_id,
                    lazy= True,
                    post_update= True,
                    primaryjoin= table_A.c.linkA_id == table_A.c.db_id,
                    remote_side= table_A.c.db_id,
                    uselist= False,
                    ) )

        pu_b = polymorphic_union( {
                        'C': table_C,
                        'B': table_B,
                        }, 'atype', 'pu_b', ) #concrete
        mapper_B = mapper( B, table_B,
                    concrete= True,
                    inherits= mapper_A,
                    polymorphic_identity= 'B',
                    polymorphic_on= pu_b.c.atype,
                    select_table= pu_b,
                    )
        mapper_B.add_property( 'linkA', relation( A,
                    foreignkey= table_B.c.linkA_id,
                    lazy= True,
                    primaryjoin= table_B.c.linkA_id == table_A.c.db_id,
                    remote_side= table_A.c.db_id,
                    uselist= False,
                    ) )
        mapper_B.add_property( 'linkB', relation( B,
                    foreignkey= table_B.c.linkB_id,
                    lazy= True,
                    post_update= True,
                    primaryjoin= table_B.c.linkB_id == table_B.c.db_id,
                    remote_side= table_B.c.db_id,
                    uselist= False,
                    ) )

        mapper_C = mapper( C, table_C,
                    concrete= True,
                    inherits= mapper_B,
                    polymorphic_identity= 'C',
                    )
        mapper_C.add_property( 'linkA', relation( A,
                    foreignkey= table_C.c.linkA_id,
                    lazy= True,
                    primaryjoin= table_C.c.linkA_id == table_A.c.db_id,
                    remote_side= table_A.c.db_id,
                    uselist= False,
                    ) )
        mapper_C.add_property( 'linkB', relation( B,
                    foreignkey= table_C.c.linkB_id,
                    lazy= True,
                    primaryjoin= table_C.c.linkB_id == table_B.c.db_id,
                    remote_side= table_B.c.db_id,
                    uselist= False,
                    ) )



        #populate
        a = A()
        b = B()
        b1 = B()
        c = C()
        a.linkA = a
        a.name = 'anna'
        b.linkB = b1
        b.linkA = a
        b.name = 'ben'
        b.dataB = 'gun'
        b1.name = 'bb1'
        b1.dataB = 'b1'
        c.name = 'cc'
        c.dataC = 'mc'

        session = create_session()
        session.save(a)
        session.save(b)
        session.save(b1)
        session.save(c)
        session.flush()

        expects = [
            dict( klas= A, table= table_A, oid= a.db_id, exp_single= str(a),
                    exp_multi = [ str(a), str(b), str(b1), str(c) ]),
            dict( klas= B, table= table_B, oid= b.db_id, exp_single= str(b),
                    exp_multi = [ str(b), str(b1), str(c) ]),
            dict( klas= C, table= table_C, oid= c.db_id, exp_single= str(c),
                    exp_multi = [ str(c) ]),

        ]

        me.query( session, expects, idname='db_id' )

        """
A.query_ALL_instances: AssertionError: exp=['A( linkA=>A/id1/anna name=anna )', 'B( linkB=>B/id1/bb1 linkA=>A/id1/anna name=ben dataB=gun )', 'B( linkB=None linkA=None name=bb1 dataB=b1 )', 'C( linkB=None linkA=None name=cc dataC=mc dataB=None )'], res=['A( linkA=>A/id1/anna name=anna )', 'B( linkB=>C/id1/cc linkA=>A/id1/anna name=ben dataB=gun )', 'B( linkB=None linkA=None name=bb1 dataB=b1 )', 'C( linkB=None linkA=None name=cc dataC=mc dataB=None )']
A.query_SUB_instances: AssertionError: exp=['B( linkB=>B/id1/bb1 linkA=>A/id1/anna name=ben dataB=gun )', 'B( linkB=None linkA=None name=bb1 dataB=b1 )', 'C( linkB=None linkA=None name=cc dataC=mc dataB=None )'], res=['B( linkB=>C/id1/cc linkA=>A/id1/anna name=ben dataB=gun )', 'B( linkB=None linkA=None name=bb1 dataB=b1 )', 'C( linkB=None linkA=None name=cc dataC=mc dataB=None )']
B.query_BASE_instances: AssertionError: exp=['B( linkB=>B/id1/bb1 linkA=>A/id1/anna name=ben dataB=gun )', 'B( linkB=None linkA=None name=bb1 dataB=b1 )'], res=['B( linkB=>C/id1/cc linkA=>A/id1/anna name=ben dataB=gun )', 'B( linkB=None linkA=None name=bb1 dataB=b1 )']
B.query_ALL_instances: AssertionError: exp=['B( linkB=>B/id1/bb1 linkA=>A/id1/anna name=ben dataB=gun )', 'B( linkB=None linkA=None name=bb1 dataB=b1 )', 'C( linkB=None linkA=None name=cc dataC=mc dataB=None )'], res=['B( linkB=>C/id1/cc linkA=>A/id1/anna name=ben dataB=gun )', 'B( linkB=None linkA=None name=bb1 dataB=b1 )', 'C( linkB=None linkA=None name=cc dataC=mc dataB=None )']


"""



if __name__ == '__main__':
    setup()
    unittest.main()
