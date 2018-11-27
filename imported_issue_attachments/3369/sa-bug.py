#!/usr/bin/env pypy

import sqlalchemy as sa

from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DBSessionFactory = sessionmaker(autoflush=True, autocommit=False)
Base = declarative_base()


class RuleSet(Base):
    '''Represents a rule set file.'''

    __tablename__ = 'rule_set'
    __table_args__ = {'mysql_engine':'InnoDB', 'sqlite_autoincrement':True}

    id = sa.Column(sa.String(20), primary_key=True, index=True, nullable=False)
    engine_name = sa.Column(sa.String(10), index=True, nullable=False)
    hash = sa.Column(sa.String(64), nullable=False)
    content = sa.Column(sa.LargeBinary(10*2**20), nullable=False)

    def __init__(self, engine_name, id, content):
        '''Create a new RuleSet.'''
        assert isinstance(engine_name, basestring)
        self.id = id
        self.engine_name = engine_name
        self.content = content
        self.hash = sha256(content).hexdigest()

    @property
    def json(self):
        return {
            'engine': self.engine_name,
            'id': self.id,
            'hash': self.hash,
            'content': self.content.encode('base64'),
        }


class ScanContext(Base):
    '''Represents the context for a scan.'''

    __tablename__ = 'scan_context'
    __table_args__ = (
        sa.Index(
            'idx_scan_context__prev_report_query',
            'user_language',
            'user_role',
            'rule_set_id',
            'custom_rules_hash',
        ),
        {'mysql_engine':'InnoDB', 'sqlite_autoincrement':True},
    )

    id = sa.Column(sa.Integer, primary_key=True, index=True)
    user_language = sa.Column(sa.String(20), nullable=False)
    user_role = sa.Column(sa.String(20), nullable=True)
    rule_set_id = sa.Column(
        sa.String(20), sa.ForeignKey('rule_set.id'), nullable=True)
    rule_set_hash = sa.Column(sa.String(64), nullable=True)
    custom_rules_hash = sa.Column(sa.String(64), nullable=True)
    priority = sa.Column(sa.String(20), nullable=False)

    ## orm refs
    rule_set = sa.orm.relationship(
        RuleSet,
        primaryjoin=(rule_set_id==RuleSet.id),
    )

    def __init__(self, user_role='', user_language='en', rule_set=None,
            custom_rules_hash=None, priority='default'):
        '''Create a new ScanContext.  '''
        # rule_set -> !custom_rules_hash == !rule_set or !custom_rules_hash
        # custom_rules_hash -> !rule_set == !custom_rules_hash or !rule_set
        assert (not custom_rules_hash) or (not rule_set)

        self.user_role = user_role
        self.user_language = user_language
        self.rule_set = rule_set
        if self.rule_set is not None:
            self.rule_set_hash = rule_set.hash
        else:
            self.rule_set_hash = None
        self.custom_rules_hash = custom_rules_hash
        self.priority = priority

    @property
    def json(self):
        if self.rule_set is not None:
            rule_set_id = self.rule_set.id
        elif self.rule_set_id is not None:
            rule_set_id = self.rule_set_id
        else:
            rule_set_id = None

        return {
            'user_role' : self.user_role,
            'user_language' : self.user_language,
            'rule_set_id' : rule_set_id,
            'rule_set_hash' : self.rule_set_hash,
            'priority' : self.priority,
            'custom_rules_hash' : self.custom_rules_hash,
        }


engine = sa.create_engine("mysql+pymysql://PUT YOUR DATA BASE HERE", echo=True)
Base.metadata.create_all(engine)

DBSessionFactory.configure(bind=engine)
db = DBSessionFactory()

passed_test = False

try:
    print [sc.json for sc in db.query(ScanContext).all()]
    s = ScanContext()
    s.rule_set_id = 'rule_set_1'
    print s.json
    db.add(s)
    db.commit()
    print [sc.json for sc in db.query(ScanContext).all()]
except sa.exc.IntegrityError:
    passed_test = True
finally:
    db.rollback()
    engine.execute("DROP TABLE %s" % ScanContext.__table__.name)
    engine.execute("DROP TABLE %s" % RuleSet.__table__.name)

if passed_test:
    print "passed test"
else:
    print "failed test"

