from sqlalchemy import *
pg_engine= create_engine('sqlite://', echo=True)
people = Table("people", pg_engine,
   Column('key', String, primary_key=True),
   Column('firstname', String),
   Column('lastname', String),
).create()

peoplesites = Table("peoplesites", pg_engine,
    Column('person', String, ForeignKey("people.key"),  
primary_key=True),
    Column('site', String),
).create()

class PersonSite(object):pass
class Person(object):pass
    
PersonSite.mapper = mapper(PersonSite, peoplesites)

Person.mapper = mapper(Person, people,
              properties = {
        'Sites' : relation(PersonSite.mapper, uselist=True,
             primaryjoin=(peoplesites.c.person==people.c.key)),
#               this version specifies the foreignkey explicitly and then it works
#             primaryjoin=(peoplesites.c.person==people.c.key), foreignkey=peoplesites.c.person),
      },
    )


p = Person()
p.key = 'im the key'
p.firstname = 'asdf'
ps = PersonSite()
ps.site = 'asdf'
p.Sites.append(ps)
objectstore.flush()