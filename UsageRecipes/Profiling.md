## Query Timing
 * SQLAlchemy 0.7 and above:


    #!python
    from sqlalchemy import event
    from sqlalchemy.engine import Engine
    import time
    import logging
     
    logging.basicConfig()
    logger = logging.getLogger("myapp.sqltime")
    logger.setLevel(logging.DEBUG)
    
    @event.listens_for(Engine, "before_cursor_execute")
    def before_cursor_execute(conn, cursor, statement, 
                            parameters, context, executemany):
        context._query_start_time = time.time()
        logger.debug("Start Query: %s" % statement)
    
    @event.listens_for(Engine, "after_cursor_execute")
    def after_cursor_execute(conn, cursor, statement, 
                            parameters, context, executemany):
        total = time.time() - context._query_start_time
        logger.debug("Query Complete!")
        logger.debug("Total Time: %f" % total)
    
    if __name__ == '__main__':
        from sqlalchemy import *
     
        engine = create_engine('sqlite://')
     
        m1 = MetaData(engine)
        t1 = Table("sometable", m1, 
                Column("id", Integer, primary_key=True),
                Column("data", String(255), nullable=False),
            )
     
        conn = engine.connect()
        m1.create_all(conn)
     
        conn.execute(
            t1.insert(), 
            [%d" % x} for x in xrange(100000)]({"data":"entry)
        )
     
        conn.execute(
            t1.select().where(t1.c.data.between("entry 25", "entry 7800")).order_by(desc(t1.c.data))
        )


 Note that to apply the events to just a particular engine, not the `Engine` class as a whole, use `event.listen()` with the engine:


    #!python
    engine = create_engine('sqlite://')
    event.listen(engine, "before_cursor_execute", before_cursor_execute)
    event.listen(engine, "after_cursor_execute", after_cursor_execute)



 * SQLAlchemy 0.5 and 0.6 (won't work correctly with 0.7, as the `execute()` callable in the deprecated `ConnectionProxy` interface no longer wraps the execution !)


    #!python
    from sqlalchemy.interfaces import ConnectionProxy
    import time
    import logging
     
    logging.basicConfig()
    logger = logging.getLogger("myapp.sqltime")
    logger.setLevel(logging.DEBUG)
     
    class TimerProxy(ConnectionProxy):
        def cursor_execute(self, execute, cursor, statement, parameters, context, executemany):
            now = time.time()
            try:
                return execute(cursor, statement, parameters, context)
            finally:
                total = time.time() - now
                logger.debug("Query: %s" % statement)
                logger.debug("Total Time: %f" % total)
     
    if __name__ == '__main__':
        from sqlalchemy import *
     
        engine= create_engine('sqlite://', proxy=TimerProxy())
     
        m1 = MetaData(engine)
        t1 = Table("sometable", m1, 
                Column("id", Integer, primary_key=True),
                Column("data", String(255), nullable=False),
            )
     
        conn = engine.connect()
        m1.create_all(conn)
     
        conn.execute(
            t1.insert(), 
            [%d" % x} for x in xrange(100000)]({"data":"entry)
        )
     
        conn.execute(
            t1.select().where(t1.c.data.between("entry 25", "entry 7800")).order_by(desc(t1.c.data))
        )


 * SQLAlchemy 0.4 and below: use the attached scripts.

 Usage:


    import saprofile
    saprofile.enable_profiling()
    ...
    print saprofile.profiled_statements

