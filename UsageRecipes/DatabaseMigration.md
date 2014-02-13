# Database migration

Database migration requires a possibility to issue "alter table" statements for tables that changed. It should be able to drop tables that where removed, and detect tables that are new to issue them for creation.

The create/drop stuff is quite easy. Altering tables is what probably needs more work.

Data migration is another issue and quite outside the scope of getting it done automatically.

As a startpoint for discussion, how would sqlalchemy be able to generate alter table statements?

## Third party tools

 Migrate::
  [migrate](http://code.google.com/p/sqlalchemy-migrate/) adds migration support to SA > 0.4

 Miruku::
  [miruku](http://trac.ollix.org/miruku/) is another tool based on SA

 Gerald::
  [gerald](http://halfcooked.com/code/gerald/) is an indipendent tool, not based on SA, that support migrations on MySQL, Oracle and Postgres
