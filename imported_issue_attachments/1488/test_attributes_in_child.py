#!/usr/bin/env python2.5

# Fails with Python-2.5.4 and SQLAlchemy-0.5.5
# There is happening something very strange, which causes B.attr not to cover A.attr even though B is a child of A.

import sqlalchemy
import sqlalchemy.ext.declarative
import nose



class TestAttributesInChild(object):
    def setup(self):
        global Base,A,B,C
        Base = sqlalchemy.ext.declarative.declarative_base(mapper=sqlalchemy.orm.mapper)
        class Ext1(sqlalchemy.orm.interfaces.AttributeExtension):
            noinherit=True
            def set(self, state, value, oldvalue, initiator):
                return value*2

        class Ext2(sqlalchemy.orm.interfaces.AttributeExtension):
            noinherit=True
            def set(self, state, value, oldvalue, initiator):
        	return value
        
	class Ext3(sqlalchemy.orm.interfaces.AttributeExtension):
            noinherit=True
            def set(self, state, value, oldvalue, initiator):
        	return value*3

        class A(Base):
            __tablename__='A'
            Id = sqlalchemy.Column( sqlalchemy.types.Integer, primary_key=True, autoincrement=True)
            objectType = sqlalchemy.Column( sqlalchemy.types.String(128), nullable=False)
            attr = sqlalchemy.orm.column_property(sqlalchemy.Column(sqlalchemy.types.Integer()), extension = Ext1())
            __mapper_args__ = {'polymorphic_on': objectType, 'polymorphic_identity':'A'}

        class B(A):
            __mapper_args__ = {'polymorphic_identity':'B'}
        
	class C(B):
            attr = sqlalchemy.orm.column_property(A.attr, extension = Ext3())
            __mapper_args__ = {'polymorphic_identity':'B'}
    
    def teardown(self):
        sqlalchemy.orm.clear_mappers()

    def test_proper_attr_extensions(self):
        a=A()
        b=B()
	c=C()
        nose.tools.eq_(id(A.attr.impl.extensions),id(B.attr.impl.extensions))
        nose.tools.assert_not_equals(id(A.attr.impl.extensions),id(C.attr.impl.extensions))

    def test_proper_instance_attr_extensions(self):
    	a=A()
	b=B()
	c=C()
	a.attr=2
	b.attr=2
	c.attr=2
	nose.tools.eq_(a.attr,4)
	nose.tools.eq_(b.attr,4)
	nose.tools.eq_(c.attr,6)
    
    def test_xlast(self):
    	a=A()
	b=B()
	c=C()
