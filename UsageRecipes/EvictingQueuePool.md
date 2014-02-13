# {{{EvictingQueuePool}}}

This module provides a class {{{EvictingQueuePool}}} that can be used as an alternative connection pool strategy for SQLAlchemy. It is intended for situations where it is desirable for connections to be closed soon after they become idle, for example when a RDBMS with a limited number of connections is used concurrently by a large number of clients.

This code is the result of the discussion at http://groups.google.com/group/sqlalchemy/browse_thread/thread/b0d2a6ee8048c63e .

It comes without any warranties but has been used for several months in a production environment with hundreds of clients and has probably handled hundreds of thousands of connections.

This code has been tested with SQLAlchemy 0.4 and 0.5.  It relies on undocumented SQLAlchemy internals, such as the presence of {{{sqlalchemy.queue.QueuePool.mutex}}}, therefore care should be taken when using it with newer versions.

## Usage

Use by passing {{{EvictingQueuePool}}} to {{{sqlalchemy.engine.create_engine}}} in parameter {{{poolclass}}}, for example:


    engine = sqlalchemy.engine.create_engine(url,
                poolclass=EvictingQueuePool, eviction_timeout=30.0)


See the source code for further usage information.

