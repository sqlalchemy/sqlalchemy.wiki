from sqlalchemy import *
from sqlalchemy.orm import *


engine = create_engine('sqlite:///', echo=True)
metadata = MetaData(bind=engine)
Session = sessionmaker()

class Folder(object):
    def __init__(self, id_, name):
        self.id = id_
        self.name = name

    def __repr__(self):
        return '<Folder id=%s name=%s>' % (self.id, self.name)


tbl_folder = Table('folder', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String(255), nullable=False),
)
tbl_folder_hier = Table('folder_hier', metadata,
    Column('parent', Integer, ForeignKey('folder.id'), nullable=False),
    Column('child', Integer, ForeignKey('folder.id'), nullable=False),
)
mapper(Folder, tbl_folder, properties={
        'id': tbl_folder.c.id,
        'name': tbl_folder.c.name,
        'children': relation(Folder,
            secondary=tbl_folder_hier,
            primaryjoin=tbl_folder.c.id==tbl_folder_hier.c.parent,
            secondaryjoin=tbl_folder.c.id==tbl_folder_hier.c.child,
            backref='parent',
        ),
    })

metadata.create_all()

session = Session()

f1 = Folder(1, 'foo')
f2 = Folder(2, 'bar')
f3 = Folder(3, 'baz')
f1.children.append(f2)
f1.children.append(f3)

session.save(f1)
session.commit()

session.query(Folder).filter(Folder.parent == None).all()
session.close()
