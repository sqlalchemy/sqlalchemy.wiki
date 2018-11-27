CREATE USER schema1 IDENTIFIED BY password;
CREATE USER schema2 IDENTIFIED BY password;
GRANT connect, resource TO schema1, schema2;

create table schema1.parent
  ( a number primary key );

create table schema2.parent
  ( a number primary key );
  
create table schema1.child
  ( a number );
  
alter table schema1.child add constraint fk_child
  foreign key (a)
  references schema1.parent;

grant select on schema2.parent to schema1;