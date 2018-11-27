CREATE USER schema1 IDENTIFIED BY password;
CREATE USER schema2 IDENTIFIED BY password;
GRANT connect, resource, create synonym, create public synonym, create database link TO schema1, schema2;
CREATE TABLE schema1.table1 (col1 VARCHAR2(30));
INSERT INTO schema1.table1 VALUES ('schema 1, table 1');
CREATE TABLE schema2.table1 (col1 VARCHAR2(30));
INSERT INTO schema2.table1 VALUES ('schema 2, table 1');
CREATE TABLE schema2.table2 (col1 VARCHAR2(30));
INSERT INTO schema2.table2 VALUES ('schema 2, table 2');
COMMIT;

CREATE SYNONYM schema1.simplePrivateSyn FOR schema1.table1;
CREATE PUBLIC SYNONYM simplePublicSyn FOR schema1.table1;
GRANT SELECT ON schema2.table1 TO schema1;
CREATE SYNONYM schema1.crossSchemaSyn FOR schema2.table1;
CREATE DATABASE LINK schema2 CONNECT TO schema2 IDENTIFIED BY password USING 'orcl';
CREATE SYNONYM schema1.withLinkAndOwner FOR schema2.table2@schema2;
CREATE SYNONYM schema1.withLinkNoOwner FOR table2@schema2;

-- now for the ones that should fail
-- do -not- GRANT SELECT ON schema2.table2 TO schema1;
CREATE PUBLIC SYNONYM table2 FOR schema2.table2;
CREATE SYNONYM schema1.publicCannotSee FOR table2;
CREATE SYNONYM schema1.crossSchemaSynCannotSee FOR schema2.table2;
CREATE SYNONYM schema1.throughLinkCannotSee FOR schema1.table1@schema2;




