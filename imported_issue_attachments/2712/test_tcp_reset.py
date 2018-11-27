# imports
import sys
import subprocess
from sqlalchemy import create_engine, exc

# connect to pg server
SERVER_ADDR = "xx.xx.xx.xx"
SERVER_PORT = "5432"
engine = create_engine("postgresql+psycopg2://scott:tiger@" + SERVER_ADDR + "/template1")
conn = engine.connect()

# NOTE: following bit is linux-specific, and requires sudo permission
# insert iptables rule to cause tcp reset next time underlying connection is used
PREFIX = ["sudo", "iptables"]
SUFFIX = ["-p", "tcp", "-d", SERVER_ADDR, "--dport", SERVER_PORT,
        "-j", "REJECT", "--reject-with", "tcp-reset"]
subprocess.check_call(PREFIX + ["-A", "OUTPUT"] + SUFFIX)
try:

    # Connection *should* throw
    #   "DatabaseError: (DatabaseError) server closed the connection unexpectedly"
    # and Connection._handle_dbapi_error() should mark the connection as invalid.
    # However, PGDialect.is_disconnect() doesn't catch this message,
    # which 1) causes a spurious InterfaceError inside _handle_dbapi_error(),
    # and 2) the connection isn't invalidated
    try:
        conn.execute("select 1")
    except exc.DBAPIError:
        err = sys.exc_info()[1]
    else:
        raise RuntimeError, "iptables failed to reset connection"

    assert type(err) is exc.DatabaseError, "unexpected type: %r" % type(err)
    assert "server closed the connection unexpectedly" in str(err), "unexpected message: %r" % str(err)
    assert conn.invalidated, "connection should have been invalidated"
    print "tcp reset correctly handled"

finally:
    # remove rule from iptables
    subprocess.check_call(PREFIX + ["-D", "OUTPUT"] + SUFFIX)
