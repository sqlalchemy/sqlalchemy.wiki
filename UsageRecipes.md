# Theatrum Chemicum [*](http://en.wikipedia.org/wiki/Theatrum_Chemicum)

A variety of techniques to use with SQLAlchemy.

----

  * [Examples Included in the SQLAlchemy Distribution](http://www.sqlalchemy.org/docs/orm/examples.html)
  * Schema Techniques
    * [View objects, including query and DDL capability](Views)
    * [Drop all foreign key constraints explicitly, then all tables.  Foolproof.](DropEverything)
  * ORM Configuration
    * [Create a data getter method, auto-map a column to it via a decorator](QuickHybrid)
    * [Multiple Primary Mappers per Class (a.k.a how to do entity_name using SQLAlchemy 0.5 and above)](EntityName)
    * [eagerload-capable relationship to the "last"/"first" item etc](RelationshipToLatest)
    * [Load polymorphically with polymorphic identity stored elsewhere](PolymorphicOnAnotherTable)
    * [How to map to PostgreSQL INHERITS partitions](PostgreSQLInheritance)
    * [How to use CASE for polymorphic_on to produce more flexible polymorphic loading schemes](CaseBasedPolymorphicOn)
  * Validation / Types
    * [Validate column-based attributes based on the type of column.](ValidateOnType)
    * [Set up attribute validation/coercion events with all values of a certain type, typically a customized type](ValidateAllOccurrencesOfType)
    * [A "case-insensitive-string" type illustrating filtered comparison operators](StringComparisonFilter)
    * [Mark mapped columns as "not updatable" or "not insertable"](UpdatableInsertable)
  * Encryption
    * [Symmetric encryption using client side functions](SymmetricEncryptionClientSide)
    * [Symmetric encryption using server side functions](SymmetricEncryptionServerSide)
    * [Database-side password crypt() using hybrid properties](DatabaseCrypt)
  * Versioning
    * [Separate Version Tables (SQLA distribution example)](http://www.sqlalchemy.org/docs/orm/examples.html#versioned-objects)
    * [Issue INSERT instead of UPDATE for changes to an entity](VersionedRows)
    * [Store key/values vertically, versioning all changes](VersionedMap)
  * ORM Querying
    * [Apply filtering criteria to all Query objects, such as a "public" column, a timestamp range, or similar](FilteredQuery)
    * [Load related objects using a separate query, manually "knit" together results into collections on the parent object](DisjointEagerLoading)
    * [Iterate through a very large set of rows a chunk at a time, in O(N) time, i.e. not using LIMIT/OFFSET](RangeQuery-and-WindowedRangeQuery)
  * Session techniques
    * [How to efficiently delete "orphans" via a many-to-many relationship](ManyToManyOrphan)
    * [A recipe for ensuring the memory/database uniqueness of an object based on an attribute value](UniqueObject)
    * [Allow the ORM to automatically update relationship attributes when a foreign key attribute has changed](ExpireRelationshipOnFKChange)
    * [Handy ways to temporarily disable autoflush](DisableAutoflush)
    * [Temporarily use a distinct session / make database calls within after_commit()](UniqueSession)
    * [Build a @property that's cached, expires when the database changes](ExpiryMemoized)
    * [How to DELETE items in a collection before INSERT occurs, to maintain unique constraints](UniqueConstraintCollection)
    * [Share user-defined state between a Session and its Connections; modify SQL, such as adding SQL comments or changing table names, on a per-Session/context basis](SessionModifiedSQL)
    * [Create in-memory "indexes" to find different kinds of objects in a Session](SessionIndexing)
    * [Add query-time information to loaded ORM instances, such as FOR UPDATE etc](TrackQueryInfoOnOrmObjects)
  * Graphing / Documentation
    * [How to implement an EXPLAIN SQL element to analyze queries](Query-Plan-SQL-construct)
    * [Generate diagrams from your database and mappers with GraphViz](SchemaDisplay)
    * [Dump any schema to OmniGraffle](SchemaToGraffle)
    * [Profiling queries](Profiling)
  * SQL Constructs
    * [Warn for SELECT statements where tables in the FROM clause aren't joined together](FromLinter)
    * [Use window functions (ROW_NUMBER() OVER) for all LIMIT / OFFSET](WindowFunctionsByDefault)
    * [Add SQL comments to arbitrary elements of a SQL statement](CompiledComments)
    * [SELECT...INTO](SelectInto)
    * [render a Postgresql VALUES expression (i.e. constant table)](PGValues)
    * [render a specific index of a Postgresql ARRAY expression](PGArrayIndex)
    * [create a Table-like object that is just like an existing Table, but different name](PartitionTable)
  * From the Blog
    * [Django-style Database Routers in SQLAlchemy](http://techspot.zzzeek.org/2012/01/11/django-style-database-routers-in-sqlalchemy/) - (January 2012) Illustrates how to build rule-based database selection into the Session object.
    * [Value Agnostic Types, Part II](http://techspot.zzzeek.org/2011/10/29/value-agnostic-types-part-ii/) - (October 2011) Integrating smart value objects at the type level using TypeDecorator.
    * [Hybrids and Value Agnostic Types, Part I](http://techspot.zzzeek.org/2011/10/21/hybrids-and-value-agnostic-types/) - (October 2011) Creating smart value objects that integrate extremely well with the ORM.
    * [Magic, a "New" ORM](http://techspot.zzzeek.org/2011/05/17/magic-a-new-orm/) (May 2011) Use declarative to create your own "mini-ORM", using whatever configurational patterns suit your needs.
    * [Storing/Using Enumerations](http://techspot.zzzeek.org/2011/01/14/the-enum-recipe/) (January 2011) Combines ENUM or CHAR with a nice in-Python usage pattern, replacing the need for cumbersome lookup tables.
    * [Polymorphic Associations](http://techspot.zzzeek.org/2007/05/29/polymorphic-associations-with-sqlalchemy/) (May 2007) An old article, explains the basics of an association from many different parents to a particular target.

