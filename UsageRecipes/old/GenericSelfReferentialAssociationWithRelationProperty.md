# Generic self-referential association with relation property

This page contains a generic example of a self-referential class with a relation property (attribute), which is easily accessible from within your program code. The code is virtually identical to the code used in the [broker/stocks example](http://www.sqlalchemy.org/docs/05/reference/ext/associationproxy.html#building-complex-views), but has one less class/table, and some extra primaryjoin's.

The goal is to have an object which can have a collection of objects which are of it's own type. Furthermore their relation has it's own property/attribute.

The **UML class diagram** is as follows:

     +----------+
     | myObject |
     +----------+ 0..*
     | name     | -------+
     +----------+        |
     +----------+        |
         ^               |
    0..* |               |
         |               |
         +---------------+
                 .
                 .
                 .
       +-------------------+     
       | AssociationObject |
       +-------------------+
       | myProperty        |
       +-------------------+
       +-------------------+


Which translates to the following **database schema**:

    +------------+        +-------------------------------------------+
    | myObjects  |        |            AssociationObjects             |
    +----+-------+        +------------+-----------------+------------+
    | id | name  |        | myObjectID | otherMyObjectID | myProperty |
    +----+-------+        +------------+-----------------+------------+
    +----+-------+        +------------+-----------------+------------+

The following **Python code** realizes the database schema in ''SQLite'' through ''SQLAlchemy'', and provides classes accordingly:

    #!python
    from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, ForeignKey
    from sqlalchemy.orm import sessionmaker, mapper, relation
    from sqlalchemy.ext.associationproxy import association_proxy
    from sqlalchemy.orm.collections import attribute_mapped_collection
    
    engine = create_engine('sqlite:///test.db', echo=True)
    metadata = MetaData()
    Session = sessionmaker(bind=engine)
    session = Session()
    
    def createAssociationObject(otherMyObject, myProperty):
        return AssociationObject(otherMyObject=otherMyObject, myProperty=myProperty)
    
    class MyObject(object):
        myObjects = association_proxy('myPropertyProxy', 'myProperty', creator=createAssociationObject)
    
        def __init__(self, name, myObjects=None):
            self.name = name
            self.myObjects = myObjects if myObjects else {}
        
        def __str__(self):
            # potential infinit recursion
            #return "<myObject(name=%s, myObjects=%s)>" % (self.name, self.myObjects)
            return "<myObject(name=%s, #myObjects=%i)>" % (self.name, len(self.myObjects))
        
        def __repr__(self):
            return self.__str__()
    
    class AssociationObject(object):
        def __init__(self, myObject=None, otherMyObject=None, myProperty=0):
            self.myObject = myObject
            self.otherMyObject = otherMyObject
            self.myProperty = myProperty
    
    myObjectsTable = Table("myObjects", metadata,
       Column('id', Integer, primary_key=True),
       Column('name', String(25), nullable=False),
    )
    
    AssociationObjectsTable = Table("associationObjects", metadata,
      Column('myObjectID', Integer, ForeignKey('myObjects.id'), primary_key=True),
      Column('otherMyObjectID', Integer, ForeignKey('myObjects.id'), primary_key=True),
      Column('myProperty', Integer),
    )
    
    mapper(MyObject, myObjectsTable, properties={
        'myPropertyProxy': relation(AssociationObject,
            collection_class=attribute_mapped_collection('myProperty'),
            primaryjoin=AssociationObjectsTable.c.myObjectID==myObjectsTable.c.id,)
    })
    
    mapper(AssociationObject, AssociationObjectsTable, properties={
        'myObject': relation(MyObject,
            primaryjoin=AssociationObjectsTable.c.myObjectID==myObjectsTable.c.id,),
        'otherMyObject': relation(MyObject,
            primaryjoin=AssociationObjectsTable.c.otherMyObjectID==myObjectsTable.c.id,)
    })
    
    metadata.create_all(engine)

We can then use the **example Python code** below to use these classes, and utilizing the relations:

    #!python
    myObject1 = MyObject('testObject1')
    myObject2 = MyObject('testObject2')
    myObject3 = MyObject('testObject3')
    
    myObject1.myObjects[myObject2](myObject2) = 1
    myObject2.myObjects[myObject1](myObject1) = 1
    myObject3.myObjects[myObject2](myObject2) = 1
    myObject3.myObjects[myObject1](myObject1) = 2
    
    session.add(myObject1)
    session.add(myObject2)
    session.add(myObject3)
    session.commit()
    
    for myObject in session.query(MyObject).order_by(MyObject.id):
        print myObject
        for otherMyObject, myProperty in myObject.myObjects.items():
            print "\t" + str(otherMyObject), str(myProperty)

This produces the following **output**:

    <myObject(name=testObject1, #myObjects=1)>
            <myObject(name=testObject2, #myObjects=1)> 1
    <myObject(name=testObject2, #myObjects=1)>
            <myObject(name=testObject1, #myObjects=1)> 1
    <myObject(name=testObject3, #myObjects=2)>
            <myObject(name=testObject2, #myObjects=1)> 1
            <myObject(name=testObject1, #myObjects=1)> 2

And the **SQLite database** is filled as follows:

    +------------------+        +-------------------------------------------+
    | myObjects        |        |            AssociationObjects             |
    +----+-------------+        +------------+-----------------+------------+
    | id | name        |        | myObjectID | otherMyObjectID | myProperty |
    +----+-------------+        +------------+-----------------+------------+
    | 1  | testObject1 |        | 1          | 2               | 1          |
    | 2  | testObject2 |        | 2          | 1               | 1          |
    | 3  | testObject3 |        | 3          | 2               | 1          |
    +----+-------------+        | 3          | 1               | 2          |
                                +------------+-----------------+------------+


Written by Arn Vollebregt