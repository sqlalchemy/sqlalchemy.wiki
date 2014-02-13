# Theatrum Chemicum ^[*](http://en.wikipedia.org/wiki/Theatrum_Chemicum)^

A variety of techniques to use with SQLAlchemy.

----
## Official Recipes from the SQLAlchemy Developers

  * [Examples Included in the SQLAlchemy Distribution](http://www.sqlalchemy.org/docs/orm/examples.html)
  * Schema Techniques
    * [View objects, including query and DDL capability](UsageRecipes/Views)
    * [Drop all foreign key constraints explicitly, then all tables.  Foolproof.](UsageRecipes/DropEverything)
    * [Use schema attachment events to automate schema naming and construction conventions](UsageRecipes/NamingConventions)
    * [Find all tables that depend on another table](UsageRecipes/DependentTables)
  * ORM Configuration
    * [Map with declarative, autoload the tables from the database *after* the configuration is otherwise complete](UsageRecipes/DeclarativeReflection)
    * [Reflect a whole database, generate classes and include relationships for all the foreign keys](UsageRecipes/AutoRelationships)
    * [Map an attribute to a SQL function, on both input and output](UsageRecipes/FunctionAttribute)
    * [A userland version of Session.mapper](UsageRecipes/SessionAwareMapper)
    * [Create a data getter method, auto-map a column to it via a decorator](UsageRecipes/QuickHybrid)
    * [Multiple Primary Mappers per Class (a.k.a how to do entity_name using SQLAlchemy 0.5 and above)](UsageRecipes/EntityName)
    * [Define multi-column indexes in declarative mixins](UsageRecipes/MultiKeyIndexesInMixins)
    * [eagerload-capable relationship to the "last"/"first" item etc](UsageRecipes/RelationshipToLatest)
    * [Use declarative classes with concrete inheritance including an abstract concrete base + polymorphic union](UsageRecipes/DeclarativeAbstractConcreteBase)
    * [Build a relationship between two differently typed columns (such as string->int)](UsageRecipes/RelationshipOnCast)
    * [Load polymorphically with polymorphic identity stored elsewhere](UsageRecipes/PolymorphicOnAnotherTable)
    * ["Bake" the statement used by a certain Query so that it uses the compilation cache.](UsageRecipes/BakedQuery)
    * [How to map to PostgreSQL INHERITS partitions](UsageRecipes/PostgreSQLInheritance)
    * [How to use CASE for polymorphic_on to produce more flexible polymorphic loading schemes](UsageRecipes/CaseBasedPolymorphicOn)
    * [Iterate through the properties of a mapper in the order in which the attributes were *created* (not applied to a class)](UsageRecipes/IteratePropsInCreationOrder)
  * Validation / Types
    * [Validate column-based attributes based on the type of column.](UsageRecipes/ValidateOnType)
    * [Set up attribute validation/coercion events with all values of a certain type, typically a customized type](UsageRecipes/ValidateAllOccurrencesOfType)
    * [A "case-insensitive-string" type illustrating filtered comparison operators](UsageRecipes/StringComparisonFilter)
    * [Symmetric encryption/encoding using either a @hybrid property, or a TypeDecorator](UsageRecipes/SymmetricEncryption)
    * [Database-side password crypt() using hybrid properties](UsageRecipes/DatabaseCrypt)
  * Versioning
    * [Separate Version Tables (SQLA distribution example)](http://www.sqlalchemy.org/docs/orm/examples.html#versioned-objects)
    * [Issue INSERT instead of UPDATE for changes to an entity](UsageRecipes/VersionedRows)
    * [Store key/values vertically, versioning all changes](UsageRecipes/VersionedMap)
  * ORM Querying
    * [A Query that filters everything on a "deleted" (or similar) column](UsageRecipes/PreFilteredQuery)
    * [Load objects, "eagerly" load collections in a separate query](UsageRecipes/DisjointEagerLoading)
    * [relations that can all be filtered on a common Query option, e.g. on a temporal range or similar](UsageRecipes/GlobalFilter)
    * [Iterate through a very large set of rows a chunk at a time, in O(N) time, i.e. not using LIMIT/OFFSET](UsageRecipes/WindowedRangeQuery)
  * Session techniques
    * [How to efficiently delete "orphans" via a many-to-many relationship](UsageRecipes/ManyToManyOrphan)
    * [A recipe for ensuring the memory/database uniqueness of an object based on an attribute value](UsageRecipes/UniqueObject)
    * [Allow the ORM to automatically update relationship attributes when a foreign key attribute has changed](UsageRecipes/ExpireRelationshipOnFKChange)
    * [Handy ways to temporarily disable autoflush](UsageRecipes/DisableAutoflush)
    * [Temporarily use a distinct session / make database calls within after_commit()](UsageRecipes/UniqueSession)
    * [Build a @property that's cached, expires when the database changes](UsageRecipes/ExpiryMemoized)
    * [How to DELETE items in a collection before INSERT occurs, to maintain unique constraints](UsageRecipes/UniqueConstraintCollection)
    * [Share user-defined state between a Session and its Connections; modify SQL, such as adding SQL comments or changing table names, on a per-Session/context basis](UsageRecipes/SessionModifiedSQL)
    * [Create in-memory "indexes" to find different kinds of objects in a Session](UsageRecipes/SessionIndexing)
  * Graphing / Documentation
    * [How to implement an EXPLAIN SQL element to analyze queries](UsageRecipes/Explain)
    * [Generate diagrams from your database and mappers with GraphViz](UsageRecipes/SchemaDisplay)
    * [Dump any schema to OmniGraffle](UsageRecipes/SchemaToGraffle)
    * [Profiling queries](UsageRecipes/Profiling)
  * SQL Constructs
    * [Use window functions (ROW_NUMBER() OVER) for all LIMIT / OFFSET](UsageRecipes/WindowFunctionsByDefault)
    * [SELECT...INTO](UsageRecipes/SelectInto)
    * [render a Postgresql VALUES expression (i.e. constant table)](UsageRecipes/PGValues)
    * [render a specific index of a Postgresql ARRAY expression](UsageRecipes/PGArrayIndex)
    * [create a Table-like object that is just like an existing Table, but different name](UsageRecipes/PartitionTable)
    * [Render a SQL construct with bound parameters inline](UsageRecipes/BindsAsStrings)
  * From the Blog
    * [Django-style Database Routers in SQLAlchemy](http://techspot.zzzeek.org/2012/01/11/django-style-database-routers-in-sqlalchemy/) - (January 2012) Illustrates how to build rule-based database selection into the Session object.
    * [Value Agnostic Types, Part II](http://techspot.zzzeek.org/2011/10/29/value-agnostic-types-part-ii/) - (October 2011) Integrating smart value objects at the type level using TypeDecorator.
    * [Hybrids and Value Agnostic Types, Part I](http://techspot.zzzeek.org/2011/10/21/hybrids-and-value-agnostic-types/) - (October 2011) Creating smart value objects that integrate extremely well with the ORM.
    * [Magic, a "New" ORM](http://techspot.zzzeek.org/2011/05/17/magic-a-new-orm/) (May 2011) Use declarative to create your own "mini-ORM", using whatever configurational patterns suit your needs.
    * [Storing/Using Enumerations](http://techspot.zzzeek.org/2011/01/14/the-enum-recipe/) (January 2011) Combines ENUM or CHAR with a nice in-Python usage pattern, replacing the need for cumbersome lookup tables.
    * [Polymorphic Associations](http://techspot.zzzeek.org/2007/05/29/polymorphic-associations-with-sqlalchemy/) (May 2007) An old article, explains the basics of an association from many different parents to a particular target.

## User Contributed Recipes
   * [Storing images in databases](UsageRecipes/StoringImages)
   * [Using Declarative, how to compute a sub-total of a selected number of items](UsageRecipes/DeclarativeComputeTotalOfSubquery)
   * [How to Create a Self-Referencing Table in Declarative](UsageRecipes/DeclarativeSelfReferencingTable)
   * [Automatically Generating Primary Key Sequences for Oracle/Firebird](UsageRecipes/AutoSequenceGeneration)
   * [Handling unique constraint exception](UsageRecipes/UniqueConstraintExceptionHandling)
   * [SELECT AS labelling](UsageRecipes/SelectAsLabel)
   * [SELECT ... INTO OUTFILE](UsageRecipes/SelectIntoOutfile)
   * [SELECT ... WHERE upper(...) LIKE '...'](UsageRecipes/SelectUpperLike)
   * [How to implement safe per-row sequences](UsageRecipes/SafeCounterColumns) 
   * [Use JSON to store data](UsageRecipes/JSONColumn)
   * [A generic __repr__ and __init__ for mapped objects](UsageRecipes/GenericOrmBaseClass)
   * [Using SQLAlchemy with py2exe and py2app](UsageRecipes/Py2exePy2app)
   * [A class that uses WITH RECURSIVE to generate hierarchical structures](UsageRecipes/PgsqlRecursive)
   * [A QueuePool variant that evicts recycled connections soon after they expire](UsageRecipes/EvictingQueuePool)


## Very Old / Outdated

   * [Password encryption using separate salt column + database crypt function](UsageRecipes/HashProperty)
   * [Inline bindparams so that queries can be copy pasted to a SQL console](UsageRecipes/old/DebugInlineParams)
   * [How to create a relation property with the same name as the column](UsageRecipes/old/PropertyWithSameNameAsColumn)
   * [Multiple Foreign Key Relationships Between Two Tables](UsageRecipes/old/MultiFkRelations)
      * [Dropping Relations With Multiple Foreign Keys](UsageRecipes/old/MultiFkDelete)
   * [Many to Many Select Demonstration](UsageRecipes/old/ManyToManySelect)
      * [Many to Many Select over a Range](UsageRecipes/old/ManyToManySelectRange)
   * [Outer Left Join Example plus Basic Mapping to Arbitrary Select](UsageRecipes/old/OuterLeftJoin)
   * [How to update the database with a nested hash/list structure](UsageRecipes/old/ProcHash)
   * [Generic self-referential association with relation property](UsageRecipes/old/GenericSelfReferentialAssociationWithRelationProperty)
   * [How to automatically create table definitions from an existing database](UsageRecipes/old/AutoCode)



