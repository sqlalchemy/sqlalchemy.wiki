create table languages (
    id          serial          not null,
    iso_code    char(2)         not null,
    language    varchar(100)    not null,

    constraint pk_language 
        primary key(id)
);

create table invasives (
    id      serial          not null,
    foobar  varchar(50),

    constraint pk_invasive
        primary key (id)
);

create table invasive_names (
    invasive_id integer not null,
    language_id integer not null,
    name        varchar(100) not null,
    

    constraint pk_invasive_names
        primary key(invasive_id, language_id)
);

insert into languages values (1, 'fr', 'French');
insert into languages values (2, 'de', 'German');
insert into languages values (3, 'en', 'English');

insert into invasives values (1, 'species 1');
insert into invasives values (2, 'species 2');
insert into invasives values (3, 'species 3');

insert into invasive_names values (1, 1, 'species 1 french');
insert into invasive_names values (1, 3, 'species 1 english');
insert into invasive_names values (3, 2, 'species 1 german');
insert into invasive_names values (3, 3, 'species 1 english');
