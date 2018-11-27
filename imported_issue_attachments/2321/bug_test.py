'''
Created on Nov 9, 2011

@author: Administrator
'''

from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.orm.session import sessionmaker

engine = create_engine("sqlite:///:memory:")
#engine = create_engine("postgres://test_seqware:test_seqware@descartes.its.unc.edu/random")
metadata = MetaData(bind=engine)
session = sessionmaker(bind=engine)()

class Entity(object):
    pass

class ChildEntity1(Entity):
    pass

class ChildEntity2(Entity):
    pass

class Identification(object):
    pass

class Account(Identification):
    pass

class Group(Identification):
    pass

class AccessControl(object):
    pass

# Identification
identification = Table(
    "identification",
    metadata,
    Column("identification_id", Integer, primary_key=True),
    Column("name", String(32)),
    Column("type", String(16))
)

# account
account = Table(
    "account",
    metadata,
    Column("parent_identification_id", Integer, ForeignKey("identification.identification_id"), primary_key=True)
)

# account_group
account_group = Table(
    "account_group",
    metadata,
    Column("parent_identification_id", Integer, ForeignKey("identification.identification_id"), primary_key=True),
)

# account_account_group
account_account_group = Table(
    "account_account_group",
    metadata,
    Column("account_identification_id", Integer, ForeignKey("account.parent_identification_id"), primary_key=True),
    Column("account_group_identification_id", Integer, ForeignKey("account_group.parent_identification_id"), primary_key=True)
)

entity = Table(
    "entity",
    metadata,
    Column("entity_id", Integer, primary_key=True),
    Column("creator_identification_id", Integer, ForeignKey("identification.identification_id")),
    Column("type", String(16))
)

child_entity_1 = Table(
    "child_entity_1",
    metadata,
    Column("parent_entity_id", Integer, ForeignKey("entity.entity_id"), primary_key=True)
)

child_entity_2 = Table(
    "child_entity_2",
    metadata,
    Column("parent_entity_id", Integer, ForeignKey("entity.entity_id"), primary_key=True)
)

access_control = Table(
    "access_control",
    metadata,
    Column("entity_id", Integer, ForeignKey("entity.entity_id"), primary_key=True),
    Column("identification_id", Integer, ForeignKey("identification.identification_id"), primary_key=True),
    Column("operation", String(32), primary_key=True)
)

entity_mapper = mapper(
    Entity,
    entity,
    properties={
        "creator_identification":relationship(Identification, backref="entities"),
        "access_controls":relationship(AccessControl, backref="entity")
    },
    polymorphic_on=entity.c.type,
    with_polymorphic='*'
)

child_entity_1_mapper = mapper(
    ChildEntity1,
    child_entity_1,
    inherits=Entity,
    polymorphic_identity='child_entity_1'
)

child_entity_2_mapper = mapper(
    ChildEntity2,
    child_entity_2,
    inherits=Entity,
    polymorphic_identity='child_entity_2'
)

identification_mapper = mapper(
    Identification,
    identification,
    polymorphic_on=identification.c.type,
    with_polymorphic='*'
)

account_mapper = mapper(
    Account,
    account,
    properties={
        "groups":relationship(
            Group,
            secondary=account_account_group,
            backref="users"
        )
    },
    inherits=Identification,
    polymorphic_identity='account'
)

group_mapper = mapper(
    Group,
    account_group,
    inherits=Identification,
    polymorphic_identity='account_group'
)

other_foo_mapper = mapper(
    AccessControl,
    access_control
)

metadata.reflect()
metadata.drop_all()
metadata.create_all()

passes_table = account.join(account_account_group).join(account_group)
fails_table = passes_table.join(identification, onclause=identification.c.identification_id == account.c.parent_identification_id)
where_clause = and_(identification.c.identification_id == 1, identification.c.name != "foo")
# Note that the where clause can be omitted in the next statement, and the same error will occur
passes_group_select = passes_table.select().with_only_columns([account_group.c.parent_identification_id])
fails_group_select = fails_table.select().where(where_clause).with_only_columns([account_group.c.parent_identification_id])

def crazy_query(group_select):
    return (
        session.query(Entity)
        .join(
            AccessControl,
            Entity.entity_id == AccessControl.entity_id
        )
        .filter(and_(
            or_(
                AccessControl.identification_id.in_(group_select),
                AccessControl.identification_id == 1
            ),
            AccessControl.operation.in_(["bar"])
        ))
    )

print passes_group_select
assert crazy_query(passes_group_select).all() == []
assert crazy_query(fails_group_select).all() == []

