from sqlalchemy import orm
from sqlalchemy import MetaData,Table,ForeignKeyConstraint,create_engine,and_
engine=create_engine('mysql://go_select:amigo@mysql.ebi.ac.uk:4085/go_latest',echo=False)
	
meta=MetaData(bind=engine)
Session=orm.sessionmaker(bind=engine)

def MyISAM(*args,**kw):
    kw.update(dict(useexisting=True,autoload=True))
    return Table(*args,**kw)

# see http://www.geneontology.org/GO.database.schema.shtml

term=MyISAM('term',meta)

graph_path=MyISAM('graph_path',meta,
    ForeignKeyConstraint(['term1_id'],['term.id']),
    ForeignKeyConstraint(['term2_id'],['term.id']))

class Term(object): pass

orm.mapper(Term,term,properties={
    'descendants' : orm.relation(Term,secondary=graph_path,
        primaryjoin  =term.c.id == graph_path.c.term1_id,
        secondaryjoin=term.c.id == graph_path.c.term2_id,
        order_by=graph_path.c.distance.asc(),lazy=True),

    # same as above only lazy='dynamic'
    'broken' : orm.relation(Term,secondary=graph_path,
        primaryjoin  =term.c.id == graph_path.c.term1_id,
        secondaryjoin=term.c.id == graph_path.c.term2_id,
        order_by=graph_path.c.distance.asc(),lazy='dynamic'),
})

def test():
    import sys
    id='GO:0005576'
    if len(sys.argv)>1: id=sys.argv[1]
    go=Session().query(Term).filter(Term.acc == '%s' % id).first()
    for a in go.descendants:
        print a.name,a.acc
        break  # OK works!
    for a in go.broken:
        print a.name,a.acc
    
if __name__=='__main__':
    test()
