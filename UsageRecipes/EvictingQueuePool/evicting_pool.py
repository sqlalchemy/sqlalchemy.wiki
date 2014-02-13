"""
Provides EvictingQueuePool, a specialization of QueuePool that evicts
recycled connections soon after they expire, not only on next
checkout.

See discussion at
http://groups.google.com/group/sqlalchemy/browse_thread/thread/b0d2a6ee8048c63e

This implementation differs from the one discussed in that it doesn't
use the "recycle" timeout, which is counted starting from when the
connection is _checked out_ from the pool.  Instead it uses a separate
timeout, `eviction_timeout', that counts starting from when it is
_returned_ into the pool.

See also files pool.py and queue.py at
http://www.sqlalchemy.org/trac/browser/lib/sqlalchemy?rev=4549:76604709d2ff
"""

from threading import Lock, Thread
from time import sleep, time
from traceback import print_exc

from sqlalchemy.pool import _ConnectionRecord
from sqlalchemy.pool import QueuePool

class _EvictableConnectionRecord(_ConnectionRecord):
    """
    Specialization of _ConnectionRecord that can invalidate the
    connection in a thread-safe manner when it is older than a given
    age.
    """

    def __init__(self, pool):
        super(_EvictableConnectionRecord, self).__init__(pool)
        self.lock = Lock()
        self.return_time = None

    def get_connection(self):
        """
        As _ConnectionRecord.get_connection but thread-safe.
        """

        try:
            self.lock.acquire()
            return super(_EvictableConnectionRecord, self).get_connection()
        finally:
            self.lock.release()

    def invalidate(self, e=None):
        """
        As _ConnectionRecord.invalidate but thread-safe.
        """

        try:
            self.lock.acquire()
            return super(_EvictableConnectionRecord, self).invalidate(e)
        finally:
            self.lock.release()

    def set_return_time(self, return_time):
        """
        As _ConnectionRecord.invalidate but thread-safe.
        """

        try:
            self.lock.acquire()
            self.return_time = return_time
        finally:
            self.lock.release()

    def try_evict(self, min_age_seconds):
        """
        If the age of the connection is greater than min_age_seconds,
        invalidate the connection.
        """

        try:
            self.lock.acquire()
            if self.connection is not None \
                    and self.return_time is not None \
                    and time() - self.return_time > min_age_seconds:
                super(_EvictableConnectionRecord, self).invalidate()
        finally:
            self.lock.release()

class EvictingQueuePool(QueuePool, Thread):
    """
    A specialization of QueuePool that evicts recycled connections
    soon after they expire, not only on next checkout.
    """

    def __init__(self,
                 creator,
                 pool_size=5,
                 max_overflow=10,
                 timeout=30,
                 eviction_timeout=30.0,
                 eviction_test_interval=5.0,
                 **params):
        """
        Initialize as per QueuePool.__init__ and accept additional
        parameters: `eviction_timeout' specifies how soon after a
        connection is returned to the pool it becomes eligible for
        eviction, and `eviction_test_interval' specifies how long to
        sleep between attempts to evict expired connections.  The
        maximum lifetime of an idle connection is approximately
        between `eviction_timeout' and
        `eviction_timeout'+`eviction_test_interval' seconds.

        If `eviction_timeout` is None or negative, records won't be
        evicted.  In this case, this class behaves the same as
        `QueuePool`.
        """

        super(EvictingQueuePool, self).__init__(creator=creator,
                                                pool_size=pool_size,
                                                max_overflow=max_overflow,
                                                timeout=timeout,
                                                **params)
        Thread.__init__(self)
        self._eviction_test_interval = eviction_test_interval
        self._eviction_timeout = eviction_timeout
        # No point in starting the eviction thread if connections will
        # never expire
        if self._eviction_timeout is not None \
                and self._eviction_timeout >= 0:
            self.setDaemon(True)
            self.setName("EvictingQueuePool idle eviction thread")
            self.start()

    def create_connection(self):
        """
        Return a new _EvictableConnectionRecord instead of a
        _ConnectionRecord instance.
        """

        return _EvictableConnectionRecord(self)

    def do_return_conn(self, conn):
        """
        As QueuePool.do_return_conn but remember the current time in
        the connection record.
        """

        conn.set_return_time(time())
        super(EvictingQueuePool, self).do_return_conn(conn)

    def run(self):
        """
        Run forever, repeatedly checking for connections that can be
        evicted.
        """
        try:
            while True:
                sleep(self._eviction_test_interval)
                self._pool.mutex.acquire()
                try:
                    for connection_record in self._pool.queue:
                        connection_record.try_evict(self._eviction_timeout)
                finally:
                    self._pool.mutex.release()
        except:
            print_exc()
