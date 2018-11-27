#! /usr/bin/env python

import sqlalchemy as sa
import sqlalchemy.sql.expression as se


engine = sa.create_engine('sqlite:///:memory:', echo=True)
conn = engine.connect()
metadata = sa.MetaData(engine)

srcTable = sa.Table('srcTableName', metadata,
                   sa.Column('EngineId', sa.Integer),
                   sa.Column('TimeStamp', sa.DateTime),
                   sa.Column('ProductionMean', sa.Float))

metadata.create_all()

producing = se.case([(srcTable.c.ProductionMean >= 1.0, 0)], else_=1)
changeTrack = sa.select([srcTable.c.EngineId,
                         producing.label('is_producing'),
                         se.over(se.func.lag(producing),
                                 partition_by=srcTable.c.EngineId,
                                 order_by=se.asc(srcTable.c.TimeStamp)
                                 ).label('was_producing'),
                         srcTable.c.TimeStamp,
                         srcTable.c.ProductionMean]
                        ).cte('changeTrack')

changes = sa.select([changeTrack.c.EngineId,changeTrack.c.is_producing, changeTrack.c.TimeStamp],
                    changeTrack.c.is_producing != changeTrack.c.was_producing
                    ).cte('changes')

intervals = sa.select([changes.c.EngineId, changes.c.is_producing, changes.c.TimeStamp.label('interval_start'),
                       se.over(se.func.lead(changes.c.TimeStamp),
                               partition_by=changes.c.EngineId,
                               order_by=se.asc(changes.c.TimeStamp)
                               ).label('interval_end')]
                      ).cte('interval')

interval_length = se.func.datediff('hour', intervals.c.interval_start, intervals.c.interval_end)

query = sa.select([intervals.c.EngineId, intervals.c.is_producing,
                   intervals.c.interval_start, intervals.c.interval_end,
                   interval_length.label('interval_length')],
                  sa.and_(interval_length > 4, intervals.c.is_producing == 0)
                  ).order_by(intervals.c.EngineId, intervals.c.interval_start)

rproxy = conn.execute(query)

for row in rproxy.fetchmany(100):
    print row
