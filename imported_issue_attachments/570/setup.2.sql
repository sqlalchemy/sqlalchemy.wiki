CREATE DOMAIN varchardom
  AS character varying(10)
   CONSTRAINT varchardom_check CHECK (((VALUE)::text ~* '[A-Z]'::text)); -- Make sure it contains letters

/* The check constraint is arbitrary, but it's that type of standardized data 
   validation that I'm trying to do using domain types. */

create table test
(
	id serial primary key,
	MyColumn varchardom
);

create table testconv
(
	id serial primary key,
	MyColumn varchar(10)
);
