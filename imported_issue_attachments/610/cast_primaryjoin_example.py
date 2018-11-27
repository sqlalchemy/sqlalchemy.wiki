from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.databases.postgres import PGInet

meta = MetaData()

powerdns_records_table = Table(
    'records', meta,
    Column('id', Integer, primary_key=True),
    Column('name', Unicode(80)),
    Column('content', Unicode(200)),
)

dhcp_hosts_table = Table(
    'dhcp_hosts', meta,
    Column('id', Integer, primary_key=True),
    Column('ip_address', PGInet, nullable=False),
    )

class DhcpHost(object):
    pass

class DnsRecord(object):
    pass
    
mapper(DhcpHost, dhcp_hosts_table)

mapper(DnsRecord, powerdns_records_table,
    properties={
        'dhcphost': relation(DhcpHost,
            primaryjoin=(cast(powerdns_records_table.c.content,PGInet)==dhcp_hosts_table.c.ip_address),
            _local_remote_pairs = [(powerdns_records_table.c.content, dhcp_hosts_table.c.ip_address)],
            foreign_keys=[powerdns_records_table.c.content],
            #remote_side=[dhcp_hosts_table.c.ip_address],
            #viewonly=True,
            ),
        }
    )

engine = create_engine('postgres://scott:tiger@localhost/test', echo=True)

meta.drop_all(engine)
meta.create_all(engine)
sess = sessionmaker(bind=engine)()

h1 = DhcpHost()
h1.ip_address = '127.0.0.1'

sess.add(h1)

r1 = DnsRecord()
r1.name = 'foo.com'
r1.dhcphost = h1
sess.add(r1)

sess.commit()

r1 = sess.query(DnsRecord).filter(DnsRecord.name=='foo.com').one()
assert r1.dhcphost.ip_address == '127.0.0.1'

