#!/usr/bin/env python

from sqlalchemy import Column, create_engine, func, Integer, String
from sqlalchemy.orm import column_property, Query
from sqlalchemy.ext.declarative import declarative_base

engine = create_engine('sqlite:///:memory:', echo=True)

Base = declarative_base()


class School(Base):
    __tablename__ = 'wg_school'
    id = Column('scid', Integer, primary_key=True)
    name = Column(String(100))
    arco_name = Column(String(150))
    display_name = column_property(func.coalesce(arco_name, name))


if __name__ == '__main__':
    q = Query(School).order_by(func.lower(School.display_name))

    print q

    # in Git master

    """
    SELECT
        wg_school.scid AS wg_school_scid,
        coalesce(wg_school.arco_name, wg_school.name) AS coalesce_1,
        wg_school.name AS wg_school_name,
        wg_school.arco_name AS wg_school_arco_name
    FROM
        wg_school
    ORDER BY
        lower(Annotatedcoalesce(wg_school.arco_name, wg_school.name))
    """

    # vs in 0.8.4

    """
    SELECT
        wg_school.scid AS wg_school_scid,
        coalesce(wg_school.arco_name, wg_school.name) AS coalesce_1,
        wg_school.name AS wg_school_name,
        wg_school.arco_name AS wg_school_arco_name
    FROM
        wg_school
    ORDER BY
        lower(coalesce(wg_school.arco_name, wg_school.name))
    """
