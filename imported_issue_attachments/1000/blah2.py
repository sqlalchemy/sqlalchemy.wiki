from sqlalchemy import *
from sqlalchemy import orm
from sqlalchemy.databases.mysql import *

metadata = MetaData()
tTest =  Table('Test', metadata,
    Column(u'boolTest', Boolean(), default=True, nullable=False),
    mysql_engine='InnoDB',
    )

tTestTwo =  Table('TestTwo', metadata,
    Column(u'boolTest', Boolean(), default=PassiveDefault(text('default 1')), nullable=False),
    mysql_engine='InnoDB',
    )


db_url = "mysql://ed:ed@localhost/ed"
engine = create_engine(db_url)
conn = engine.connect()
metadata.create_all(bind=conn)


"""
Dumping the tables with mysqldump yields the following definitions:

--
-- Table structure for table `Test`
--

DROP TABLE IF EXISTS `Test`;
CREATE TABLE `Test` (
  `boolTest` tinyint(1) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

--
-- Table structure for table `TestTwo`
--

DROP TABLE IF EXISTS `TestTwo`;
CREATE TABLE `TestTwo` (
  `boolTest` tinyint(1) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1;


"""
