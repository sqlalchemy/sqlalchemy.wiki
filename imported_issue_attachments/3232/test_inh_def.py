# nodes_def.py
from sqlalchemy import create_engine, ForeignKey
from sqlalchemy import Column, Date, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, backref


engine = create_engine("postgresql://bkoz:bkoz@localhost:5432/test", echo=False)
Base = declarative_base()

########################################################################
class Node(Base):
    __tablename__ = "node"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    type = Column(String)

    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return "<{}>".format(self.name)

    __mapper_args__ = {
        'polymorphic_on': type,
        'polymorphic_identity': 'node'
    }


class Data(Node):
    def __repr__(self):
        return "({})".format(self.name)

    __mapper_args__ = {
        'polymorphic_identity': 'data'
    }


class Struc(Data):
    def __repr__(self):
        return "struc({})".format(self.name)

    __mapper_args__ = {
        'polymorphic_identity': 'struc'
    }


class Calc(Node):
    def __repr__(self):
        return "[{}]".format(self.name)

    __mapper_args__ = {
        'polymorphic_identity': 'calc'
    }


########################################################################
class Link(Base):
    __tablename__ = "link"

    id = Column(Integer, primary_key=True)
    start_id = Column(Integer, ForeignKey("node.id"))
    end_id = Column(Integer, ForeignKey("node.id"))
    label = Column(String)

    start_node = relationship("Node", primaryjoin="Link.start_id==Node.id", backref='out_links')
    end_node = relationship("Node", primaryjoin="Link.end_id==Node.id", backref='in_links')

    def __init__(self, n1, n2, label=""):
        self.label = label
        self.start_node = n1
        self.end_node = n2


    def __repr__(self):
        return "<Link {0} {1} -> {2}>".format(self.label, self.start_node, self.end_node)

# create tables
Base.metadata.create_all(engine)
