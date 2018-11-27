
from sa_gentestbase import *
MBase=Base
class AB( Test_AB0):

    def test_ABC_poly_1__inh_t__Ap___Alz_T__inhB_A__Bp_B__Blz_T__BAp___inhC_A__Cp_A__Clz_T__CAp___CBp_( me):
        meta=me.meta
        table_A = Table( 'A', meta,
            Column( 'name', type= String, ),
            Column( 'db_id', primary_key= True, type= Integer, ),
            Column( 'atype', type= String, ),
        )
        table_B = Table( 'B', meta,
            Column( 'linkB_id', Integer, ForeignKey( 'B.db_id', name= 'linkB_id_fk', use_alter= True, ), ),
            Column( 'dataB', type= String, ),
            Column( 'db_id', Integer, ForeignKey( 'A.db_id', ), primary_key= True, ),
        )
        table_C = Table( 'C', meta,
            Column( 'linkC_id', Integer, ForeignKey( 'A.db_id', ), ),
            Column( 'dataC', type= String, ),
            Column( 'db_id', Integer, ForeignKey( 'B.db_id', ), primary_key= True, ),
        )

        meta.create_all()

        class A( MBase):
            props = ['name']
            data = property( lambda me: me.name)
        class B( A):
            props = ['name', 'dataB']
            data = property( lambda me: me.dataB)
        class C( B):
            props = ['name', 'dataC', 'dataB']
            data = property( lambda me: me.dataC)

        pu_a = polymorphic_union( {
                        'A': table_A.select( table_A.c.atype == 'A', ).alias( 'bz4A' ),
                        'C': join( join( table_A, table_B, table_B.c.db_id == table_A.c.db_id, ), table_C, table_C.c.db_id == table_B.c.db_id, ),
                        'B': select( [table_A, table_B.c.linkB_id, table_B.c.dataB], table_A.c.atype == 'B', from_obj= [join( table_A, table_B, table_B.c.db_id == table_A.c.db_id, )], ).alias( 'bz4B' ),
                        }, None, 'pu_a', ) #tableinh
        mapper_A = mapper( A, table_A,
                    polymorphic_identity= 'A',
                    polymorphic_on= pu_a.c.atype,
                    select_table= pu_a,
                    )

        pu_b = polymorphic_union( {
                        'C': join( join( table_A, table_B, table_B.c.db_id == table_A.c.db_id, ), table_C, table_C.c.db_id == table_B.c.db_id, ),
                        'B': select( [table_A, table_B.c.linkB_id, table_B.c.dataB], table_A.c.atype == 'B', from_obj= [join( table_A, table_B, table_B.c.db_id == table_A.c.db_id, )], ).alias( 'bz4B' ),
                        }, None, 'pu_b', ) #tableinh
        mapper_B = mapper( B, table_B,
                    inherit_condition= table_B.c.db_id == table_A.c.db_id,
                    inherits= mapper_A,
                    polymorphic_identity= 'B',
                    polymorphic_on= pu_b.c.atype,
                    select_table= pu_b,
                    )
        mapper_B.add_property( 'linkB', relation( B,
                    foreignkey= table_B.c.linkB_id,
                    lazy= True,
                    post_update= True,
                    primaryjoin= table_B.c.linkB_id == table_B.c.db_id,
                    remote_side= table_B.c.db_id,
                    uselist= False,
                    ) )

        mapper_C = mapper( C, table_C,
                    inherit_condition= table_C.c.db_id == table_B.c.db_id,
                    inherits= mapper_B,
                    polymorphic_identity= 'C',
                    )
        mapper_C.add_property( 'linkC', relation( A,
                    foreignkey= table_C.c.linkC_id,
                    lazy= True,
                    primaryjoin= table_C.c.linkC_id == table_A.c.db_id,
                    remote_side= table_A.c.db_id,
                    uselist= False,
                    ) )


        mapper_A1 = mapper( A, table_A.select( table_A.c.atype == 'A', ).alias( 'bz4A' ),
                    non_primary= True,
                    polymorphic_identity= 'A',
                    )

        mapper_B1 = mapper( B, select( [table_A, table_B.c.linkB_id, table_B.c.dataB], table_A.c.atype == 'B', from_obj= [join( table_A, table_B, table_B.c.db_id == table_A.c.db_id, )], ).alias( 'bz4B' ),
                    non_primary= True,
                    polymorphic_identity= 'B',
                    )


        def pop():
            #populate
            a = A()
            b = B()
            c = C()
            a.name = 'anna'
            b.linkB = b
            b.name = 'ben'
            b.dataB = 'gun'
            c.name = 'cc'
            c.linkC = a
            c.dataC = 'mc'

            session = create_session()
            session.save(a)
            session.save(b)
            session.save(c)
            session.flush()

            expects = [
                dict( klas= A, table= table_A, oid= a.db_id, exp_single= str(a),
                        exp_multi = [ str(a), str(b), str(c) ]),
                dict( klas= B, table= table_B, oid= b.db_id, exp_single= str(b),
                        exp_multi = [ str(b), str(c) ]),
                dict( klas= C, table= table_C, oid= c.db_id, exp_single= str(c),
                        exp_multi = [ str(c) ]),

            ]
            return expects
        expects = pop()
        me.query( create_session(), expects, idname='db_id' )

        """
SQLError: (ProgrammingError) column pu_a.datac does not exist

(SELECT "bz4A".db_id AS db_id, "bz4A".name AS name, "bz4A".atype AS atype, CAST(NULL AS TEXT) AS "dataC", CAST(NULL AS TEXT) AS "dataB", CAST(NULL AS INTEGER) AS "linkB_id", CAST(NULL AS INTEGER) AS "linkC_id"
FROM (SELECT "A".name AS name, "A".db_id AS db_id, "A".atype AS atype
FROM "A"
WHERE "A".atype = %(A_atype)s) AS "bz4A"
UNION ALL
SELECT "C".db_id AS db_id, "A".name AS name, "A".atype AS atype, "C"."dataC" AS "dataC", "B"."dataB" AS "dataB", "B"."linkB_id" AS "linkB_id", "C"."linkC_id" AS "linkC_id"
FROM "A" JOIN "B" ON "B".db_id = "A".db_id JOIN "C" ON "C".db_id = "B".db_id
UNION ALL
SELECT "bz4B".db_id AS db_id, "bz4B".name AS name, "bz4B".atype AS atype, CAST(NULL AS TEXT) AS "dataC", "bz4B"."dataB" AS "dataB", "bz4B"."linkB_id" AS "linkB_id", CAST(NULL AS INTEGER) AS "linkC_id"
FROM (SELECT "A".name AS name, "A".db_id AS db_id, "A".atype AS atype, "B"."linkB_id" AS "linkB_id", "B"."dataB" AS "dataB"
FROM "A" JOIN "B" ON "B".db_id = "A".db_id
WHERE "A".atype = %(A_aty_1)s) AS "bz4B") AS pu_a
WHERE pu_a.db_id = %(A_db_id)s ORDER BY pu_a.db_id
 LIMIT 1'

"""
if __name__ == '__main__':
    setup()
    unittest.main()
