# -*- coding: utf-8 -*-
from __future__ import absolute_import, unicode_literals

import sqlalchemy as sa

from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.ext.declarative import declarative_base

engine = sa.create_engine('sqlite:///:memory:', echo=True)

Base = declarative_base()


class User(Base):

    __tablename__ = 'users'

    id = sa.Column('id', primary_key=True)
    _public_user_name = sa.Column('public_user_name', sa.Unicode(128))
    _public_email = sa.Column('public_email', sa.Unicode(100))
    tenant_pkey = sa.Column('tenant_pkey', sa.Integer)

    @hybrid_property
    def public_user_name(self):
        return self._public_user_name

    @public_user_name.setter
    def set_user_name(self, value):
        if not self.tenant_pkey:
            raise Exception('Tenant primary key is missing')
        self._public_user_name = value
        self.user_name = '{}:{}'.format(self.tenant_pkey, value)

    @hybrid_property
    def public_email(self):
        return self._public_email

    @public_email.setter
    def set_public_email(self, value):
        if not self.tenant_pkey:
            raise Exception('Tenant primary key is missing')
        self._public_email = value


admin = User()
admin.tenant_pkey = 1
admin.public_user_name = 'admin'
admin.public_email = 'foo@localhost'
