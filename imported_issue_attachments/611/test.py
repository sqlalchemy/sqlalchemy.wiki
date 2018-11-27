from sqlalchemy import *
from sqlalchemy.orm.mapper import global_extensions
from sqlalchemy.ext.sessioncontext import SessionContext

################### set up #####################

engine = None
meta = DynamicMetaData()

def get_engine():
    "Retrieives the engine based on the current configuration"
    global engine
    if not engine:
        engine = create_engine('sqlite:///test.db', echo=False) #echo=settings.DEBUG)
        meta.connect(engine)
    elif not meta.is_bound():
        meta.connect(engine)
    return engine
    
# a function to return a session bound to our engine
def make_session():
    return create_session(bind_to=get_engine())
    
# create SessionContext with our make_session function
session_context = SessionContext(make_session)

global_extensions.append(session_context.mapper_extension)

############## tables/mappers ##################

account_table = Table('rp2p_account', meta,
                      Column('id', Integer, primary_key=True),
                      Column('account_type', String(16), nullable=False),
                      )

payment_account_table = Table('rp2p_payment_account', meta,
                              Column('account_id', Integer, ForeignKey('rp2p_account.id'), primary_key=True),
                              Column('external_id', String(256), nullable=False),
                              )

mutual_account_table = Table('rp2p_mutual_account', meta,
                             Column('account_id', Integer, ForeignKey('rp2p_account.id'), primary_key=True),
                             Column('balance', Numeric(24, 12), nullable=False),
                             )

class Account(object):
    def __init__(self, account_type):
        self.account_type = account_type

account_join = polymorphic_union(
    {'payment': account_table.join(payment_account_table),
     'mutual': account_table.join(mutual_account_table),
     }, None, 'pjoin')

account_mapper = mapper(Account, account_table, select_table=account_join, polymorphic_on=account_join.c.account_type)


class PaymentAccount(Account):
    def __init__(self, external_id):
        super(PaymentAccount, self).__init__('payment')
        self.external_id = external_id

mapper(PaymentAccount, payment_account_table, inherits=account_mapper, polymorphic_identity='payment')


class MutualAccount(Account):
    def __init__(self, balance):
        super(MutualAccount, self).__init__('mutual')
        self.balance = balance

mapper(MutualAccount, mutual_account_table, inherits=account_mapper, polymorphic_identity='mutual')


#################### tests ###########################33

meta.connect(get_engine())
meta.drop_all()
meta.create_all()
session_context.current.flush()

account = MutualAccount(100)
session_context.current.flush()

print 'Created MutualAccount ID %d.' % account.id

# succeeds
print 'Fetching MutualAccount ID %d using get_by:' % account.id,
acct = Query(MutualAccount).get_by(id=account.id)
print acct

# succeeds
print 'Fetching MutualAccount ID %d using get:' % account.id,
acct = Query(MutualAccount).get(account.id)
print acct

# succeeds
print 'Fetching Account ID %d using get_by:' % account.id,
acct = Query(Account).get_by(id=account.id)
print acct

# fails
print 'Fetching Account ID %d using get:' % account.id,
acct = Query(Account).get(account.id)
print acct


