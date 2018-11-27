from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker

Base = declarative_base()


class Folder(Base):
    __tablename__ = 'folder'

    id = Column(Integer, primary_key=True)
    owner_id = Column(Integer)
    name = Column(String(64))

    def __init__(self, name, owner_id):
        self.name = name
        self.owner_id = owner_id


class File(Base):
    __tablename__ = 'file'

    id = Column(Integer, primary_key=True)
    content = Column(String(64))
    folder_id = Column(Integer, ForeignKey('folder.id'))

    folder = relationship(Folder)

    def __init__(self, content='', folder=None):
        self.content = content
        self.folder = folder


if __name__ == '__main__':
    engine = create_engine('postgresql://localhost/testy', echo=True)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    folders = [
        Folder('abc', owner_id=1),
        Folder('def', owner_id=1),
        Folder('ghi', owner_id=1),
        Folder('123', owner_id=2),
        Folder('456', owner_id=2),
        Folder('!!!', owner_id=3)
    ]
    files = [
        # owner_id 1
        File('hello abc', folder=folders[0]),
        File('bye abc', folder=folders[0]),
        File('file def', folder=folders[1]),
        File('file ghi', folder=folders[2]),

        # owner_id 2
        File('file 123', folder=folders[3]),
        File('file 456', folder=folders[4]),

        # ownder_id 3
        File('file !!!', folder=folders[5])
    ]

    def file_count():
        return session.query(File).count()

    session.add_all(folders)
    session.add_all(files)
    session.commit()

    target_q = (session.query(File)
                .join(File.folder)
                .filter(Folder.owner_id == 1))

    # a. Correct way
    rc = (session.query(File)
          .filter(File.folder_id == Folder.id)
          .filter(Folder.owner_id == 1)
          .update({'content': 'user 1!'}, synchronize_session=False))
    print 'Correct: expected to update %d; actually updated %d of %d.' % (target_q.count(), rc, file_count())
    session.rollback()

    # b. Incorrect way that errors silently
    rc = (session.query(File)
          .join(File.folder)
          .filter(Folder.owner_id == 1)
          .update({'content': 'USER 1'}, synchronize_session=False))
    print 'Expected to update %d? Actually updated %d of %d.' % (target_q.count(), rc, file_count())
    session.rollback()

    # c. Incorrect way that errors loudly (patched)
    from sqlalchemy.orm.query import Query
    from sqlalchemy.exc import InvalidRequestError

    def _no_select_modifiers(self, meth):
        if not self._enable_assertions:
            return
        for attr, methname, notset in (
            ('_limit', 'limit()', None),
            ('_offset', 'offset()', None),
            ('_order_by', 'order_by()', False),
            ('_group_by', 'group_by()', False),
            ('_distinct', 'distinct()', False),
            ('_from_obj', 'join()', ())
        ):
            if getattr(self, attr) is not notset:
                raise InvalidRequestError(
                    "Can't call Query.%s() when %s has been called" %
                    (meth, methname)
                )
    Query._no_select_modifiers = _no_select_modifiers
    rc = (session.query(File)
          .join(File.folder)
          .filter(Folder.owner_id == 1)
          .update({'content': 'USER 1'}, synchronize_session=False))
