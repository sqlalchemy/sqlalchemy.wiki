
import unittest

from sqlalchemy import Column, Integer, ForeignKey, Unicode, create_engine
from sqlalchemy.orm import relation, scoped_session, sessionmaker
from sqlalchemy.orm.exc import MultipleResultsFound
from sqlalchemy.ext.declarative import declarative_base


DeclarativeBase = declarative_base()


class Node(DeclarativeBase):

    COMPANY = u'company'
    BRANCH_OFFICE = u'branch_office'

    __tablename__ = 'node'

    node_id = Column(Integer, primary_key=True)
    parent_id = Column(ForeignKey('node.node_id'))
    parent = relation("Node", remote_side=[node_id])
    type = Column(Unicode(16), nullable=False)

    __mapper_args__ = {
        'polymorphic_on': type,
        }


class Company(Node):

    __tablename__ = 'company'
    __mapper_args__ = {'polymorphic_identity': Node.COMPANY}

    node_id = Column(ForeignKey('node.node_id'), primary_key=True)
    name = Column(Unicode(255), nullable=False)


class BranchOffice(Node):

    __tablename__ = 'branchoffice'
    __mapper_args__ = {'polymorphic_identity': Node.BRANCH_OFFICE}

    node_id = Column(ForeignKey('node.node_id'), primary_key=True)
    name = Column(Unicode(255), nullable=False)


class Test(unittest.TestCase):

    def setUp(self):
        engine = create_engine('sqlite:///:memory:', echo=False)
        maker = sessionmaker(bind=engine)
        self.session = scoped_session(maker)
        DeclarativeBase.metadata.create_all(engine)
        coyote = Company(name='Coyote Inc')
        road_runner = Company(name='Road Runner Inc')
        idaho1 = BranchOffice(name='Bristol', parent=coyote)
        idaho2 = BranchOffice(name='Bristol', parent=road_runner)
        self.session.add(coyote)
        self.session.add(road_runner)
        self.session.add(idaho1)
        self.session.add(idaho2)
        self.session.commit()

    def test_one_raises_if_more_that_one_row(self):
        # Note that such a query is actually an implementation error
        # for what I am trying to do. The query should in fact be an
        # explicit join between Node and BranchOffice tables on
        # node_id. However, using one() is an assertion and should
        # pick up on this problem.
        self.assertRaises(
            MultipleResultsFound,
            self.session.query(Node).filter(
                Node.type==Node.BRANCH_OFFICE).filter(
                BranchOffice.name=='Bristol').one)


if __name__ == '__main__':
    unittest.main()
