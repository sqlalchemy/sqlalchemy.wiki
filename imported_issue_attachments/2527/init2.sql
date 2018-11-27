------------------
-- content_type --
------------------

create table content_type (
    id          serial      not null,
    name        varchar(64) not null,
    icon        varchar(32) not null,
    description text,

    constraint pk_content_type
        primary key(id)
);

create unique index u_idx_content_type_name
    on content_type(lower(name));

insert into content_type(name, icon) values('folder', 'folder.png');
insert into content_type(name, icon) values('page', 'page.png');
insert into content_type(name, icon) values('file', 'file.png');

-----------
-- state --
-----------

create table state (
    id      serial      not null,
    name    varchar(32) not null,

    constraint pk_state
        primary key(id)
);

create unique index u_idx_state_name
    on state(lower(name));

insert into state(name) values ('private');
insert into state(name) values ('pending');
insert into state(name) values ('published');

-----------
-- human --
-----------

create table human (
    id          serial          not null,
    login       varchar(64)     not null,
    password    char(40)        not null,
    name        varchar(128)    not null,
    first_name  varchar(128)    not null,
    gender      char,
    email       varchar(1024)   not null,
    created     timestamp       not null    default localtimestamp,
    blocked     boolean         not null    default false,

    constraint pk_human
        primary key(id),

    constraint check_human_length_password
        check (length(password) = 40),

    constraint u_idx_human_login
        unique(login),

    constraint check_human_gender
        check(gender in ('m', 'f'))
);

insert into human(first_name, name, login, password, email) values ('Admin', 'Admin', 'admin', 'd033e22ae456aeb5660fc2140aec35850c4da997', 'admin@change.this');

----------------
-- mime_major --
----------------

create table mime_major (
    id      serial      not null,
    name    varchar(64) not null,
    icon    varchar(32),

    constraint pk_mime_major
        primary key(id)
);

create unique index u_idx_mime_major_name
    on mime_major(lower(name));

insert into mime_major(name, icon) values ('application', 'application.png');
insert into mime_major(name, icon) values ('audio', 'audio.png');
insert into mime_major(name, icon) values ('image', 'image.png');
insert into mime_major(name, icon) values ('text', 'text.png');
insert into mime_major(name, icon) values ('video', 'video.png');

----------
-- mime --
----------

create table mime (
    id          serial      not null,
    name        varchar(64) not null,
    major_id    integer     not null,
    icon        varchar(32),
    ext         varchar(4),

    constraint pk_mime
        primary key(id),

    constraint fk_mime_major
        foreign key(major_id) references mime_major(id)
);

---------
-- tag --
---------

create table tag (
    id          serial      not null,
    name        varchar(64) not null,
    description text,

    constraint pk_tag
        primary key(id)
);

create unique index u_idx_tag_name
    on tag(lower(name));

-------------
-- content --
-------------

create table content (
    id                  serial          not null,
    added               timestamp       not null    default localtimestamp,
    updated             timestamp,
    title               varchar(1024)   not null,
    description         text,
    effective           timestamp,
    expiration          timestamp,
    exclude_nav         boolean         not null    default false,
    weight              integer         not null,
    customized          boolean         not null    default false,
    polymorphic_loading char,

    content_type_id     integer         not null,
    owner_id            integer         not null,
    state_id            integer         not null,
    icon_content_id     integer,
    container_id        integer,

    -- PRIMARY KEY

    constraint pk_content
        primary key(id),

    -- FOREIGN KEYS

    constraint fk_content_content_type
        foreign key(content_type_id) references content_type(id),

    constraint fk_human
        foreign key(owner_id) references human(id),

    constraint fk_state
        foreign key(state_id) references state(id),

    -- !! TWO ADDITIONNALS FK ARE ADDED LATER (circular dep) !!

    -- CHECK CONSTRAINTS

    constraint check_container
        check(id != container_id),

    constraint check_added_updated
        check(updated > added),

    constraint check_content_polymorphic_loading
        check (polymorphic_loading in ('y', 'n', 'c'))
);

create index idx_content_container_id
    on content(container_id);

create index idx_content_owner_id
    on content(owner_id);

create index idx_content_weight
    on content(weight);

create index idx_content_coalesce_updated_added 
    on content(COALESCE(updated, added));

create index idx_content_modified_today
    on content(date_trunc('day', COALESCE(updated, added)));

create index idx_content_modified_week
    on content(date_trunc('week', COALESCE(updated, added)));

create index idx_content_modified_month
    on content(date_trunc('month', COALESCE(updated, added)));

insert into content (title, content_type_id, owner_id, state_id, weight) 
values ('Home', (select id from content_type where name='folder'), 1, (select id from state where name='published'), 1);

-----------------
-- content tag --
-----------------

create table content_tag (
    content_id  integer not null,
    tag_id      integer not null,

    constraint pk_content_tag
        primary key(content_id, tag_id),

    constraint fk_content_tag_content
        foreign key (content_id) references content(id),

    constraint fk_content_tag_tag
        foreign key (tag_id) references tag(id)
);

-------------------------------------
-- content polymorphic content type --
-------------------------------------

create table content_polymorphic_loading_content_type (
    content_id      integer not null,
    content_type_id integer not null,

    constraint pk_content_polymorphic_loading_content_type
        primary key(content_id, content_type_id),

    constraint fk_content
        foreign key(content_id) references content(id),

    constraint fk_content_type
        foreign key(content_type_id) references content_type(id)
);

----------
-- page --
----------

create table page (
    content_id  integer not null,
    body        text    not null,

    constraint pk_page
        primary key(content_id),

    constraint fk_content
        foreign key(content_id) references content(id)
);

------------
-- folder --
------------

create table folder (
    content_id          integer not null,
    max_children        integer,

    constraint pk_folder
        primary key(content_id),

    constraint fk_content
        foreign key(content_id) references content(id)
);

insert into folder(content_id) values (1);

alter table content add constraint fk_folder 
    foreign key(container_id) references folder(content_id);

----------
-- data --
----------

create table data (
    content_id      integer         not null,
    mime_id         integer         not null,
    original_name   varchar(1024)   not null,
    file_size       real            not null,

    constraint pk_data
        primary key(content_id),

    constraint fk_content
        foreign key(content_id) references content(id),

    constraint fk_mime
        foreign key(mime_id) references mime(id)
);

alter table content add constraint fk_icon_data 
    foreign key(icon_content_id) references data(content_id);
