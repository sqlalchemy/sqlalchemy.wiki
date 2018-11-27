"""a directed graph example."""

from sqlalchemy import Column, ForeignKey, Integer, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker


Base = declarative_base()


class Node(Base):
    __tablename__ = 'node'
    node_id = Column(Integer, primary_key=True)

    def __init__(self, id):
        self.node_id = id

    def add_edge(self, *nodes):
        for node in nodes:
            Edge(self, node)
        return self

    def higher_neighbors(self):
        return [x.higher_node for x in self.lower_edges]

    def lower_neighbors(self):
        return [x.lower_node for x in self.higher_edges]


class Edge(Base):
    __tablename__ = 'edge'

    lower_id = Column(Integer,
                      ForeignKey('node.node_id'),
                      primary_key=True)

    higher_id = Column(Integer,
                       ForeignKey('node.node_id'),
                       primary_key=True)

    lower_node = relationship(Node,
                              primaryjoin=lower_id == Node.node_id,
                              backref='lower_edges')
    higher_node = relationship(Node,
                               primaryjoin=higher_id == Node.node_id,
                               backref='higher_edges')

    # here we have lower.node_id <= higher.node_id
    def __init__(self, n1, n2):
        self.lower_node = n1
        self.higher_node = n2


engine = create_engine('sqlite:///data.db', echo=True)
Base.metadata.create_all(engine)

session = sessionmaker(engine)()


n1 = Node(1)
n2 = Node(2)
n3 = Node(3)
n4 = Node(4)

n1.add_edge(n2)
n2.add_edge(n1)

session.add_all([n1, n2, n3, n4])
session.commit()


