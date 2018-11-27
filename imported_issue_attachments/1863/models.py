# -*- coding: utf-8 -*-
from sqlalchemy import Column, ForeignKey, Integer, String, create_engine, text
from sqlalchemy.orm import relationship, scoped_session, sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm.collections import column_mapped_collection

Base = declarative_base()

class Category(Base):
    """Represents portage categories"""

    __tablename__ = 'categories'
    id = Column('id', Integer, primary_key=True)
    name = Column('name', String, nullable=False, unique=True)

    packages = relationship("Package", backref='category', \
                             cascade='all, delete, delete-orphan', \
                             collection_class=column_mapped_collection(text("Package.key")))
    def __init__(self, name):
        self.name = name
    def __repr__(self):
        return '<%s> "%s"' % (self.__class__.__name__, self.name)

class Ebuild(Base):
    """Represents single ebuilds (cpv) in the system"""

    __tablename__ = 'ebuilds'

    id = Column('id', Integer, primary_key=True)
    cpv = Column('cpv', String, nullable=False, unique=True)
    package_id = Column('package_id', Integer, ForeignKey('packages.id'))

    def __init__(self, cpv):
        """Initialize ebuild using pkgcore's ebuild class as an argument."""
        self.cpv = cpv

    def __repr__(self):
        return '<%s> - %s' % (self.__class__.__name__, self.pcv)

class Package(Base):
    """Represents packages in the system"""

    __tablename__ = 'packages'

    id = Column('id', Integer, primary_key=True)
    key = Column('key', String, nullable=False, unique=True)
    pkg = Column('pkg', String, nullable=False)
    cat_id = Column('cat_id', Integer, ForeignKey('categories.id'))

    ebuilds = relationship(Ebuild, backref='package', \
                              cascade='all, delete-orphan', \
                              collection_class=column_mapped_collection(Ebuild.cpv))

    def __init__(self, key, pkg):
        self.key = key
        self.pkg = pkg

    def __repr__(self):
        return '<%s> - %s' % (self.__class__.__name__, self.key)

engine = create_engine('sqlite://')
Base.metadata.create_all(engine)
session = scoped_session(sessionmaker(autocommit=False,autoflush=False,bind=engine))

c = Category('xxx')
session.add(c)
session.commit()

c.packages['kala'] = Package('xxx/kala', 'kala')
session.commit()

session.flush()
session.expunge_all()

c = session.query(Category).first()
# FFFUUU
print c.packages['xxx/kala']

