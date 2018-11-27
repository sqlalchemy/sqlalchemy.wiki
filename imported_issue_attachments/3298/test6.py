from sqlalchemy.ext.automap import automap_base
from sqlalchemy import create_engine, event
from sqlalchemy.schema import Table

engine = create_engine("mysql://scott:tiger@localhost/test", echo=False)

engine.execute("SET FOREIGN_KEY_CHECKS=0")

engine.execute("""
CREATE TABLE IF NOT EXISTS `ABSTRACT_FORWARD_DESTINATION` (
`ID` bigint(20) NOT NULL AUTO_INCREMENT,
`LYNC_AFD_OPTIONS_ID` bigint(20) DEFAULT NULL,
PRIMARY KEY (`ID`),
KEY `LYNC_AFD_OPTIONS_ID` (`LYNC_AFD_OPTIONS_ID`),
CONSTRAINT `ABSTRACT_FORWARD_DESTINATION_ibfk_16` FOREIGN KEY (`LYNC_AFD_OPTIONS_ID`) REFERENCES `LYNC_AFD_OPTIONS` (`ID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8
""")

engine.execute("""
CREATE TABLE IF NOT EXISTS `LYNC_AFD_OPTIONS` (
`ID` bigint(20) NOT NULL AUTO_INCREMENT,
`ABSTRACT_FORWARD_DESTINATION_ID` bigint(20) NOT NULL,
PRIMARY KEY (`ID`),
KEY `ABSTRACT_FORWARD_DESTINATION_ID` (`ABSTRACT_FORWARD_DESTINATION_ID`),
CONSTRAINT `LYNC_AFD_OPTIONS_ibfk_3` FOREIGN KEY (`ABSTRACT_FORWARD_DESTINATION_ID`) REFERENCES `ABSTRACT_FORWARD_DESTINATION` (`ID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8
""")


@event.listens_for(Table, 'column_reflect')
def receive_column_reflect(inspector, table, column_info):
    name = column_info["name"]
    column_info["key"] = name.lower()

Base = automap_base()


class LynxAFDOptions(Base):
    __tablename__ = "LYNC_AFD_OPTIONS"

Base.prepare(engine, reflect=True)
