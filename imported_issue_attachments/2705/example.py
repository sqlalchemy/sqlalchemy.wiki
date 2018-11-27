import datetime as dt

import sqlalchemy as sa
import sqlalchemy.orm as orm

from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.ext.hybrid import hybrid_property

DATE_FORMAT = "%Y:%m:%d"

Base = declarative_base()

class Example(Base):
    __tablename__ = 'examples'

    id = sa.Column(sa.Integer, primary_key=True)
    _date = sa.Column(sa.Date)

    @hybrid_property
    def my_date(self):
        #return self._date
        return self._date.strftime(DATE_FORMAT)

    @my_date.setter
    def my_date(self, date_string):
        self._date = dt.datetime.strptime(date_string, DATE_FORMAT).date()

engine = sa.create_engine('sqlite:///:memory:', echo=False)
Session = orm.sessionmaker(bind=engine)
Base.metadata.create_all(engine)
session = Session()

if __name__ == "__main__":
    md = Example(my_date="2013:04:12")
    session.add(md)
    session.commit()
