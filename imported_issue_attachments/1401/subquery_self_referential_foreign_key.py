#!/usr/bin/env python

from contextlib import closing
from sqlalchemy import *
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm.session import sessionmaker
from sqlalchemy.orm import relation, backref, subqueryload, joinedload

engine = create_engine('sqlite:///', echo=True)

Base = declarative_base()
Base.metadata.bind = engine

class Folder(Base):
    __tablename__ = 'folder'
    __table_args__ = (
        ForeignKeyConstraint(
            ['accountid', 'parent'], 
            ['folder.accountid', 'folder.folderid']),
        {}
    )

    accountid = Column(Integer(), primary_key=True, autoincrement=False, nullable=False)
    folderid = Column(Integer(), primary_key=True, nullable=False)
    parent = Column(Integer(), primary_key=False, nullable=False)
    name = Column(String(length=50), primary_key=False, nullable=False)

    def __repr__(self):
        return "Folder(folderid=%d, accountid=%d, parent=%d, name='%s')" % \
            (self.folderid, self.accountid, self.parent, self.name)

Folder.child_folders = relation(
    Folder,
    backref=backref(
        'parent_folder',
        remote_side=[
            Folder.accountid, 
            Folder.folderid
        ],
    )
)

Base.metadata.create_all()

Session = sessionmaker(bind=engine)

with closing(Session()) as session:
    session.add_all([
        Folder(folderid=1, accountid=1, parent=0, name='s1f1'),
        Folder(folderid=2, accountid=1, parent=1, name='s1f1f1'),
        Folder(folderid=3, accountid=1, parent=1, name='s1f1f2'),
        Folder(folderid=1, accountid=2, parent=0, name='s2f1'),
        Folder(folderid=2, accountid=2, parent=1, name='s2f1f1'),
    ])
    session.commit()

with closing(Session()) as session:
    print "Querying for folderid=1, accountid=1 and its children"
    folder = session.query(Folder).\
                options(joinedload(Folder.child_folders)).\
                filter(Folder.folderid == 1).filter(Folder.accountid == 1).all()[0]
    print "**** 1111", folder
    print "**** 1111", folder.child_folders
    for child in folder.child_folders:
        if child.accountid != folder.accountid:
            print "**** 1111 GOT BAD CHILD FOLDER", child

if False:
    with closing(Session()) as session:
        # This is the bad query we get
        print "**** XXXX BAD"
        result = session.execute("""SELECT folder.folderid AS folder_folderid, folder.accountid AS folder_accountid,
               folder.parent AS folder_parent, folder.name AS folder_name,
               anon_1.folder_accountid AS anon_1_folder_accountid,
               anon_1.folder_folderid AS anon_1_folder_folderid 
        FROM (SELECT folder.accountid AS folder_accountid, folder.folderid AS folder_folderid 
              FROM folder 
              WHERE folder.folderid = 1 AND folder.accountid = 1) AS anon_1
        JOIN folder ON
             folder.accountid = folder.accountid --< THIS IS WRONG, I think it should be anon_1.accountid = folder.accountid
             AND anon_1.folder_folderid = folder.parent
        ORDER BY anon_1.folder_accountid, anon_1.folder_folderid
        """)
        for row in result:
            print row

        # This is the good query we want
        print "**** YYYY GOOD"
        result = session.execute("""SELECT folder.folderid AS folder_folderid, folder.accountid AS folder_accountid,
               folder.parent AS folder_parent, folder.name AS folder_name,
               anon_1.folder_accountid AS anon_1_folder_accountid,
               anon_1.folder_folderid AS anon_1_folder_folderid 
        FROM (SELECT folder.accountid AS folder_accountid, folder.folderid AS folder_folderid 
              FROM folder 
              WHERE folder.folderid = 1 AND folder.accountid = 1) AS anon_1
        JOIN folder ON
             anon_1.folder_accountid = folder.accountid --< THIS IS RIGHT, I think
             AND anon_1.folder_folderid = folder.parent
        ORDER BY anon_1.folder_accountid, anon_1.folder_folderid
        """)
        for row in result:
            print row
